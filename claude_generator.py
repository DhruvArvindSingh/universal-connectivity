import boto3
import json
import os
import requests
import subprocess
import tempfile
from botocore.config import Config


def get_bedrock_client():
    config = Config(
        read_timeout=120,
        connect_timeout=10,
        retries={
            'max_attempts': 3,
            'mode': 'standard'
        }
    )
    return boto3.client('bedrock-runtime', region_name=os.environ['AWS_DEFAULT_REGION'], config=config)

def read_file_safely(filepath, max_lines=100):
    """Read file content safely, limiting lines for context"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            if len(lines) > max_lines:
                return ''.join(lines[:max_lines]) + f'\n... (truncated, {len(lines)-max_lines} more lines)'
            return ''.join(lines)
    except Exception as e:
        return f"Error reading file: {str(e)}"

def analyze_codebase():
    """Analyze the current codebase structure"""
    context = ""
    
    # Read project context
    if os.path.exists('project_context.txt'):
        context += read_file_safely('project_context.txt', 200)
    
    target_language = os.environ.get('TARGET_LANGUAGE', 'all')
    
    # Sample key files based on target language
    if target_language in ['all', 'javascript']:
        js_key_files = [
            'js-peer/src/lib/libp2p.ts',
            'js-peer/src/context/ctx.tsx',
            'js-peer/src/pages/index.tsx',
            'js-peer/src/components/chat.tsx'
        ]
        
        context += "\n\n=== JavaScript/TypeScript Implementation Sample Files ===\n"
        for file in js_key_files:
            if os.path.exists(file):
                context += f"\n--- {file} ---\n"
                context += read_file_safely(file, 50)
    
    if target_language in ['all', 'go']:
        go_key_files = [
            'go-peer/main.go',
            'go-peer/chatroom.go',
            'go-peer/ui.go'
        ]
        
        context += "\n\n=== Go Implementation Sample Files ===\n"
        for file in go_key_files:
            if os.path.exists(file):
                context += f"\n--- {file} ---\n"
                context += read_file_safely(file, 50)
    
    if target_language in ['all', 'rust']:
        rust_key_files = [
            'rust-peer/src/main.rs',
            'rust-peer/src/protocol.rs'
        ]
        
        context += "\n\n=== Rust Implementation Sample Files ===\n"
        for file in rust_key_files:
            if os.path.exists(file):
                context += f"\n--- {file} ---\n"
                context += read_file_safely(file, 50)
    
    return context

def generate_code_with_claude(task_description, codebase_context, target_language):
    client = get_bedrock_client()
    
    language_context = {
        'javascript': "Focus on the JavaScript/Next.js implementation in the js-peer/ directory. Use TypeScript, React hooks, libp2p, and follow the existing patterns.",
        'go': "Focus on the Go implementation in the go-peer/ directory. Use Go modules, libp2p-go, and follow the existing patterns.",
        'rust': "Focus on the Rust implementation in the rust-peer/ directory. Use Cargo, libp2p-rust, and follow the existing patterns.",
        'all': "Consider all three implementations (JavaScript/Next.js, Go, and Rust) and provide changes for the most appropriate one(s) based on the task."
    }
    
    prompt = f"""
You are an expert software developer working on a libp2p peer-to-peer communication project called "Universal Connectivity".

This project demonstrates libp2p's capabilities across multiple programming languages and runtimes:
- **js-peer/**: Browser-based chat peer in TypeScript/Next.js with React
- **go-peer/**: Native chat peer implemented in Go with terminal UI
- **rust-peer/**: Native chat peer implemented in Rust

The project uses various libp2p transport protocols including WebTransport, WebRTC, QUIC, and TCP.
It implements GossipSub for decentralized messaging - the same protocol used by Filecoin and Ethereum.

**TARGET LANGUAGE**: {target_language}
**LANGUAGE GUIDANCE**: {language_context.get(target_language, language_context['all'])}

**TASK**: {task_description}

**CURRENT CODEBASE CONTEXT**:
{codebase_context}

Please generate the necessary code changes to implement the requested feature. Your response should include:

1. **FILES_TO_CREATE**: List any new files that need to be created with their full paths
2. **FILES_TO_MODIFY**: List any existing files that need to be modified
3. **CODE_CHANGES**: Provide the actual code for new files or specific changes for existing files
4. **INSTRUCTIONS**: Any additional setup, build, or configuration steps needed
5. **TESTING**: Suggestions for testing the implementation

Follow these guidelines:
- **JavaScript/TypeScript**: Use React hooks, TypeScript interfaces, libp2p patterns, Tailwind CSS
- **Go**: Use Go modules, proper error handling, libp2p-go patterns, terminal UI with tview
- **Rust**: Use Cargo, async/await patterns, libp2p-rust, proper error handling with anyhow
- Maintain consistency with existing code style and patterns
- Ensure cross-platform compatibility where applicable
- Consider the peer-to-peer nature of the application
- Include proper libp2p protocol handling
- Add appropriate logging and error handling

Format your response clearly with sections for each file change and include complete, working code.
"""

    body = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 8000,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ]
    }
    
    response = client.invoke_model(
        body=json.dumps(body),
        modelId=os.environ.get('AWS_BEDROCK_MODEL_ID', 'anthropic.claude-3-sonnet-20240229-v1:0'),
        accept='application/json',
        contentType='application/json'
    )
    
    response_body = json.loads(response.get('body').read())
    return response_body['content'][0]['text']

def create_branch_and_commit(branch_name, generated_content, task_description, target_language):
    """Create a new branch and commit the generated code"""
    try:
        subprocess.run(['git', 'config', 'user.name', 'Claude Bot'], check=True)
        subprocess.run(['git', 'config', 'user.email', 'claude-bot@example.com'], check=True)

        # Create and checkout new branch
        subprocess.run(['git', 'checkout', '-b', branch_name], check=True)
        
        # Create a summary file with the generated content
        with open('CLAUDE_GENERATED.md', 'w') as f:
            f.write(f"# Claude Generated Code\n\n")
            f.write(f"**Task**: {task_description}\n\n")
            f.write(f"**Target Language**: {target_language}\n\n")
            f.write(f"**Generated on**: {subprocess.check_output(['date']).decode().strip()}\n\n")
            f.write("## Generated Content\n\n")
            f.write("```\n")
            f.write(generated_content)
            f.write("\n```\n")
            f.write("\n## Next Steps\n\n")
            f.write("1. Review the generated code carefully\n")
            f.write("2. Test the implementation:\n")
            if target_language in ['all', 'javascript']:
                f.write("   - For JavaScript: `cd js-peer && npm run dev`\n")
            if target_language in ['all', 'go']:
                f.write("   - For Go: `cd go-peer && go run .`\n")
            if target_language in ['all', 'rust']:
                f.write("   - For Rust: `cd rust-peer && cargo run`\n")
            f.write("3. Make any necessary adjustments\n")
            f.write("4. Test peer connectivity and messaging\n")
        
        # Stage and commit changes
        subprocess.run(['git', 'add', '.'], check=True)
        subprocess.run(['git', 'commit', '-m', f'Add Claude generated code for {target_language}\n\nTask: {task_description}\n\nGenerated by Claude AI via Amazon Bedrock'], check=True)
        
        # Push branch
        subprocess.run(['git', 'push', '-u', 'origin', branch_name], check=True)
        
        return True
    except subprocess.CalledProcessError as e:
        print(f"Git operation failed: {e}")
        return False

def create_pull_request(branch_name, task_description, generated_content, target_language):
    """Create a pull request with the generated code"""
    github_token = os.environ['GITHUB_TOKEN']
    repo = os.environ['GITHUB_REPOSITORY']
    
    headers = {
        'Authorization': f'token {github_token}',
        'Accept': 'application/vnd.github.v3+json'
    }
    
    language_emoji = {
        'javascript': '🟨',
        'go': '🔵', 
        'rust': '🦀',
        'all': '🌐'
    }
    
    pr_body = f"""## 🤖 Claude AI Generated Code

**Task Description:** {task_description}
**Target Language:** {language_emoji.get(target_language, '🌐')} {target_language.title()}

This pull request contains code generated by Claude AI via Amazon Bedrock for the Universal Connectivity libp2p project.

## Generated Changes

```
{generated_content[:2000]}{'...' if len(generated_content) > 2000 else ''}
```

## Testing Instructions

"""
    
    if target_language in ['all', 'javascript']:
        pr_body += """
### JavaScript/Next.js Implementation
```bash
cd js-peer
npm install
npm run dev
```
"""
    
    if target_language in ['all', 'go']:
        pr_body += """
### Go Implementation  
```bash
cd go-peer
go run .
```
"""
    
    if target_language in ['all', 'rust']:
        pr_body += """
### Rust Implementation
```bash
cd rust-peer
cargo run
```
"""
    
    pr_body += """
## Review Notes

- Please review the generated code carefully
- Test peer connectivity and messaging functionality
- Verify compatibility with existing libp2p protocols
- Check for proper error handling and logging
- Test across different transport protocols (WebRTC, WebTransport, QUIC, TCP)
- Make any necessary adjustments for your specific requirements

---
*This PR was created automatically by Claude AI*
"""
    
    pr_data = {
        'title': f'{language_emoji.get(target_language, "🌐")} Claude Generated: {task_description[:50]}{"..." if len(task_description) > 50 else ""}',
        'head': branch_name,
        'base': 'main',
        'body': pr_body
    }
    
    url = f'https://api.github.com/repos/{repo}/pulls'
    response = requests.post(url, headers=headers, json=pr_data)
    
    if response.status_code == 201:
        pr_url = response.json()['html_url']
        print(f"✅ Pull request created: {pr_url}")
        return pr_url
    else:
        print(f"❌ Failed to create PR: {response.status_code}")
        print(response.text)
        return None

def main():
    task_description = os.environ['TASK_DESCRIPTION']
    branch_name = os.environ['TARGET_BRANCH']
    target_language = os.environ.get('TARGET_LANGUAGE', 'all')
    
    print(f"🚀 Generating code for task: {task_description}")
    print(f"🎯 Target language: {target_language}")
    
    # Analyze codebase
    print("📊 Analyzing codebase...")
    codebase_context = analyze_codebase()
    
    # Generate code with Claude
    print("🧠 Generating code with Claude...")
    generated_content = generate_code_with_claude(task_description, codebase_context, target_language)
    
    # Create branch and commit
    print(f"🌿 Creating branch: {branch_name}")
    if create_branch_and_commit(branch_name, generated_content, task_description, target_language):
        # Create pull request
        print("📝 Creating pull request...")
        pr_url = create_pull_request(branch_name, task_description, generated_content, target_language)
        
        if pr_url:
            print(f"🎉 Code generation completed successfully!")
            print(f"Pull request: {pr_url}")
        else:
            print("⚠️ Code generated but PR creation failed")
    else:
        print("❌ Failed to create branch and commit changes")

if __name__ == "__main__":
    main()
