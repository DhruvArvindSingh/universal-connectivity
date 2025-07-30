# Claude AI Code Generation Workflow

This repository includes an automated GitHub workflow that uses Claude AI via Amazon Bedrock to generate code for the Universal Connectivity libp2p project.

## Overview

The workflow can generate code for any of the three implementations:
- **JavaScript/Next.js** (`js-peer/`) - Browser-based chat peer with React
- **Go** (`go-peer/`) - Native terminal-based chat peer
- **Rust** (`rust-peer/`) - Native chat peer implementation

## Setup Requirements

### 1. AWS Bedrock Configuration

You need to set up the following GitHub repository secrets:

```
AWS_ACCESS_KEY_ID       # Your AWS access key
AWS_SECRET_ACCESS_KEY   # Your AWS secret key
AWS_REGION             # AWS region (e.g., us-east-1)
AWS_BEDROCK_MODEL_ID   # Claude model ID (optional, defaults to claude-3-sonnet)
```

### 2. GitHub Token

The workflow uses the default `GITHUB_TOKEN` which is automatically provided by GitHub Actions.

## How to Use

### Method 1: Manual Workflow Dispatch

1. Go to the **Actions** tab in your GitHub repository
2. Select **Claude AI Code Generation** workflow
3. Click **Run workflow**
4. Fill in the parameters:
   - **Task Description**: Describe what you want to implement
   - **Target Branch**: Branch name for the generated code (optional)
   - **Target Language**: Choose `javascript`, `go`, `rust`, or `all`

### Method 2: Issue Labels

1. Create a new GitHub issue
2. Add the label `claude-generate` to the issue
3. Describe your feature request in the issue body
4. The workflow will automatically trigger

### Method 3: Issue Comments

1. In any existing issue, comment with:
   ```
   /claude generate [your task description]
   ```
2. The workflow will automatically trigger

## Example Usage

### JavaScript/React Feature
```
Task: Add a file sharing feature to the chat interface that allows users to share files through libp2p
Target Language: javascript
```

### Go Terminal Enhancement
```
Task: Add command history and autocomplete to the terminal UI
Target Language: go
```

### Rust Protocol Implementation
```
Task: Implement a new custom protocol for peer discovery
Target Language: rust
```

### Multi-language Feature
```
Task: Add peer status indicators showing online/offline status
Target Language: all
```

## What the Workflow Does

1. **Environment Setup**: Installs Node.js, Go, Rust, and Python dependencies
2. **Codebase Analysis**: Analyzes the project structure and existing code patterns
3. **Code Generation**: Uses Claude AI to generate appropriate code based on:
   - Your task description
   - Existing code patterns and architecture
   - libp2p best practices
   - Language-specific conventions
4. **Branch Creation**: Creates a new branch with the generated code
5. **Pull Request**: Creates a PR with detailed information and testing instructions

## Generated Output

The workflow creates:
- A new branch with your generated code
- A `CLAUDE_GENERATED.md` file with the full AI response
- A pull request with:
  - Generated code preview
  - Testing instructions for each language
  - Review guidelines

## Review Guidelines

When reviewing generated code:

1. **Test Functionality**: Run the appropriate commands:
   - JavaScript: `cd js-peer && npm run dev`
   - Go: `cd go-peer && go run .`
   - Rust: `cd rust-peer && cargo run`

2. **Check Integration**: Ensure the code integrates well with existing libp2p protocols

3. **Verify Patterns**: Confirm the code follows project conventions and patterns

4. **Test Connectivity**: Test peer-to-peer connectivity and messaging

5. **Cross-Platform**: Verify compatibility across different transport protocols

## Supported Features

The AI is trained to understand and work with:
- **libp2p protocols**: GossipSub, WebRTC, WebTransport, QUIC, TCP
- **JavaScript/TypeScript**: React hooks, Next.js, Tailwind CSS
- **Go**: Terminal UI with tview, proper error handling
- **Rust**: Async/await patterns, proper error handling with anyhow
- **Peer-to-peer concepts**: DHT, peer discovery, message routing

## Troubleshooting

### Workflow Fails
- Check that all AWS secrets are properly configured
- Verify AWS Bedrock access in your region
- Check the Actions logs for specific error messages

### Generated Code Issues
- The AI provides a starting point - manual refinement may be needed
- Test thoroughly before merging
- Consider the generated code as a draft implementation

### Permission Issues
- Ensure the repository has proper permissions for creating branches and PRs
- Check that the `GITHUB_TOKEN` has sufficient permissions

## Best Practices

1. **Be Specific**: Provide detailed task descriptions for better results
2. **Choose Target Language**: Specify the most appropriate language for your feature
3. **Review Carefully**: Always review and test generated code before merging
4. **Iterate**: Use the generated code as a starting point and refine as needed
5. **Document**: Update documentation when adding new features

## Examples of Good Task Descriptions

✅ **Good**: "Add a file sharing feature to the JavaScript chat interface that uses libp2p streams to transfer files between peers, with progress indicators and file type validation"

✅ **Good**: "Implement peer discovery using mDNS in the Go implementation with proper error handling and connection retry logic"

❌ **Poor**: "Add chat features"

❌ **Poor**: "Make it better"

## Contributing

If you improve the workflow or find issues, please:
1. Create an issue describing the problem or enhancement
2. Submit a pull request with your improvements
3. Update this documentation if needed
