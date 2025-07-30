# Claude Generated Code

**Task**: Objective: Audit the entire codebase and identify improvements in:  🔐 Security Detect insecure patterns (e.g. unvalidated inputs, unsafe data handling).  Suggest best practices (e.g. input sanitization, environment variable usage).  🛠️ Maintainability Flag complex or duplicate code, unclear logic, poor naming.  Recommend modularization and better structure.  🚀 Performance Spot inefficient loops, redundant logic, unnecessary API calls.  Suggest caching or optimization where needed.  🧹 Clean-up Find dead code, unused variables/functions/imports.  List outdated or unnecessary dependencies.

**Target Language**: all

**Generated on**: Wed Jul 30 11:09:43 UTC 2025

## Generated Content

```
I'll audit the entire codebase and provide comprehensive improvements across security, maintainability, performance, and cleanup. Let me analyze each implementation systematically.

## 🔍 AUDIT FINDINGS & IMPROVEMENTS

### FILES_TO_CREATE

1. **Security & Configuration Files**
   - `js-peer/.env.local` - Environment configuration template
   - `go-peer/.env` - Go environment configuration  
   - `rust-peer/.env` - Rust environment configuration
   - `SECURITY.md` - Security guidelines documentation
   - `js-peer/src/lib/security.ts` - Input validation utilities
   - `go-peer/security/validation.go` - Input validation package
   - `rust-peer/src/security.rs` - Security utilities module

2. **Performance & Monitoring**
   - `js-peer/src/hooks/usePerformanceMonitor.ts` - Performance monitoring hook
   - `go-peer/monitoring/metrics.go` - Performance metrics
   - `rust-peer/src/metrics.rs` - Metrics collection

3. **Error Handling & Logging**
   - `js-peer/src/lib/error-handler.ts` - Centralized error handling
   - `go-peer/errors/errors.go` - Error handling utilities
   - `rust-peer/src/error.rs` - Custom error types

### FILES_TO_MODIFY

1. **JavaScript/TypeScript Files**
   - `js-peer/src/lib/libp2p.ts` - Security & performance improvements
   - `js-peer/src/context/ctx.tsx` - Error handling & cleanup
   - `js-peer/src/components/chat.tsx` - Input validation & performance
   - `js-peer/src/pages/index.tsx` - Security & UX improvements
   - `js-peer/package.json` - Dependency updates & cleanup

2. **Go Files**
   - `go-peer/main.go` - Security & error handling
   - `go-peer/chatroom.go` - Input validation & performance
   - `go-peer/ui.go` - Memory management & error handling
   - `go-peer/go.mod` - Dependency cleanup

3. **Rust Files**
   - `rust-peer/src/main.rs` - Security & performance
   - `rust-peer/src/protocol.rs` - Input validation & error handling
   - `rust-peer/Cargo.toml` - Dependency optimization

### CODE_CHANGES

#### 🔐 SECURITY IMPROVEMENTS

**FILES_TO_CREATE:**

**js-peer/.env.local**
```env
# Security Configuration
NEXT_PUBLIC_MAX_MESSAGE_LENGTH=1000
NEXT_PUBLIC_MAX_FILE_SIZE=10485760
NEXT_PUBLIC_RATE_LIMIT_MESSAGES=10
NEXT_PUBLIC_RATE_LIMIT_WINDOW=60000
NEXT_PUBLIC_ALLOWED_FILE_TYPES=image/*,text/*,application/pdf
NEXT_PUBLIC_CSP_NONCE=
NEXT_PUBLIC_LOG_LEVEL=info

# libp2p Configuration
NEXT_PUBLIC_MAX_CONNECTIONS=50
NEXT_PUBLIC_DHT_ENABLED=true
NEXT_PUBLIC_RELAY_ENABLED=true

# Development
NEXT_PUBLIC_DEBUG_MODE=false
```

**js-peer/src/lib/security.ts**
```typescript
import { z } from 'zod'

// Input validation schemas
export const messageSchema = z.object({
  content: z.string()
    .min(1, 'Message cannot be empty')
    .max(Number(process.env.NEXT_PUBLIC_MAX_MESSAGE_LENGTH) || 1000, 'Message too long')
    .regex(/^[\s\S]*$/, 'Invalid characters in message'),
  
  type: z.enum(['text', 'file', 'system']).default('text'),
  
  metadata: z.object({
    timestamp: z.number().positive(),
    version: z.string().regex(/^\d+\.\d+\.\d+$/)
  }).optional()
})

export const peerIdSchema = z.string()
  .min(10, 'Invalid peer ID')
  .regex(/^[A-Za-z0-9]+$/, 'Peer ID contains invalid characters')

export const multiaddrSchema = z.string()
  .min(5, 'Invalid multiaddr')
  .regex(/^\/[a-zA-Z0-9\/\-\.]+$/, 'Invalid multiaddr format')

// Rate limiting
const rateLimiter = new Map<string, { count: number; lastReset: number }>()
const RATE_LIMIT_WINDOW = Number(process.env.NEXT_PUBLIC_RATE_LIMIT_WINDOW) || 60000
const RATE_LIMIT_MAX = Number(process.env.NEXT_PUBLIC_RATE_LIMIT_MESSAGES) || 10

export function checkRateLimit(peerId: string): boolean {
  const now = Date.now()
  const limit = rateLimiter.get(peerId)
  
  if (!limit || now - limit.lastReset > RATE_LIMIT_WINDOW) {
    rateLimiter.set(peerId, { count: 1, lastReset: now })
    return true
  }
  
  if (limit.count >= RATE_LIMIT_MAX) {
    return false
  }
  
  limit.count++
  return true
}

// Input sanitization
export function sanitizeMessage(message: string): string {
  return message
    .replace(/<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>/gi, '')
    .replace(/<iframe\b[^<]*(?:(?!<\/iframe>)<[^<]*)*<\/iframe>/gi, '')
    .replace(/javascript:/gi, '')
    .trim()
}

// File validation
export function validateFile(file: File): { valid: boolean; error?: string } {
  const maxSize = Number(process.env.NEXT_PUBLIC_MAX_FILE_SIZE) || 10485760 // 10MB
  const allowedTypes = process.env.NEXT_PUBLIC_ALLOWED_FILE_TYPES?.split(',') || ['image/*', 'text/*']
  
  if (file.size > maxSize) {
    return { valid: false, error: 'File too large' }
  }
  
  const fileType = file.type
  const isAllowed = allowedTypes.some(type => {
    if (type.endsWith('/*')) {
      return fileType.startsWith(type.slice(0, -1))
    }
    return fileType === type
  })
  
  if (!isAllowed) {
    return { valid: false, error: 'File type not allowed' }
  }
  
  return { valid: true }
}

// CSP nonce generation
export function generateNonce(): string {
  const array = new Uint8Array(16)
  crypto.getRandomValues(array)
  return Array.from(array, byte => byte.toString(16).padStart(2, '0')).join('')
}

// Secure random ID generation
export function generateSecureId(): string {
  const array = new Uint8Array(32)
  crypto.getRandomValues(array)
  return Array.from(array, byte => byte.toString(16).padStart(2, '0')).join('')
}
```

**FILES_TO_MODIFY:**

**js-peer/src/components/chat.tsx** (Security improvements)
```typescript
// Add imports
import { messageSchema, sanitizeMessage, checkRateLimit, validateFile } from '@/lib/security'
import { z } from 'zod'

// Replace sendPublicMessage function
const sendPublicMessage = useCallback(async () => {
  if (!input.trim()) return

  try {
    // Validate input
    const validatedMessage = messageSchema.parse({
      content: input,
      type: 'text',
      metadata: {
        timestamp: Date.now(),
        version: '1.0.0'
      }
    })

    // Check rate limit
    const myPeerId = libp2p.peerId.toString()
    if (!checkRateLimit(myPeerId)) {
      setErr('Rate limit exceeded. Please wait before sending another message.')
      return
    }

    // Sanitize message
    const sanitizedMessage = sanitizeMessage(validatedMessage.content)
    
    log(`peers in gossip for topic ${CHAT_TOPIC}:`, libp2p.services.pubsub.getSubscribers(CHAT_TOPIC).toString())

    const messageWithMetadata = JSON.stringify({
      content: sanitizedMessage,
      timestamp: Date.now(),
      version: '1.0.0'
    })

    const res = await libp2p.services.pubsub.publish(CHAT_TOPIC, new TextEncoder().encode(messageWithMetadata))
    
    log('sent message to: ', res.recipients.map((peerId) => peerId.toString()))

    setMessageHistory([
      ...messageHistory,
      {
        msgId: crypto.randomUUID(),
        msg: sanitizedMessage,
        fileObjectUrl: undefined,
        peerId: myPeerId,
        read: true,
        receivedAt: Date.now(),
      },
    ])

    setInput('')
    setErr('')
  } catch (error) {
    if (error instanceof z.ZodError) {
      setErr(`Validation error: ${error.errors[0]?.message}`)
    } else {
      setErr(`Failed to send message: ${error}`)
    }
    log('Error sending message:', error)
  }
}, [input, libp2p, messageHistory, setMessageHistory, setErr])

// Add file validation to file upload
const handleFileUpload = useCallback(async (e: React.ChangeEvent<HTMLInputElement>) => {
  const file = e.target.files?.[0]
  if (!file) return

  // Validate file
  const validation = validateFile(file)
  if (!validation.valid) {
    setErr(validation.error || 'Invalid file')
    return
  }

  // Rest of file upload logic...
}, [setErr])
```

**go-peer/security/validation.go**
```go
package security

import (
	"errors"
	"regexp"
	"strings"
	"time"
	"unicode/utf8"
)

const (
	MaxMessageLength = 1000
	MaxNickLength    = 32
	RateLimitWindow  = 60 * time.Second
	RateLimitMax     = 10
)

var (
	ErrMessageTooLong     = errors.New("message too long")
	ErrInvalidCharacters  = errors.New("message contains invalid characters")
	ErrRateLimitExceeded  = errors.New("rate limit exceeded")
	ErrEmptyMessage      = errors.New("message cannot be empty")
)

// Message validation
func ValidateMessage(message string) error {
	if strings.TrimSpace(message) == "" {
		return ErrEmptyMessage
	}
	
	if len(message) > MaxMessageLength {
		return ErrMessageTooLong
	}
	
	if !utf8.ValidString(message) {
		return ErrInvalidCharacters
	}
	
	return nil
}

// Sanitize message content
func SanitizeMessage(message string) string {
	// Remove control characters except newlines and tabs
	result := strings.Map(func(r rune) rune {
		if r == '\n' || r == '\t' {
			return r
		}
		if r < 32 || r == 127 {
			return -1
		}
		return r
	}, message)
	
	return strings.TrimSpace(result)
}

// Validate nickname
func ValidateNickname(nick string) error {
	if len(nick) == 0 || len(nick) > MaxNickLength {
		return errors.New("nickname must be 1-32 characters")
	}
	
	matched, _ := regexp.MatchString("^[a-zA-Z0-9_-]+$", nick)
	if !matched {
		return errors.New("nickname contains invalid characters")
	}
	
	return nil
}

// Rate limiter
type RateLimiter struct {
	limits map[string]*limit
}

type limit struct {
	count     int
	lastReset time.Time
}

func NewRateLimiter() *RateLimiter {
	return &RateLimiter{
		limits: make(map[string]*limit),
	}
}

func (rl *RateLimiter) CheckLimit(peerID string) error {
	now := time.Now()
	
	if l, exists := rl.limits[peerID]; exists {
		if now.Sub(l.lastReset) > RateLimitWindow {
			l.count = 1
			l.lastReset = now
		} else if l.count >= RateLimitMax {
			return ErrRateLimitExceeded
		} else {
			l.count++
		}
	} else {
		rl.limits[peerID] = &limit{
			count:     1,
			lastReset: now,
		}
	}
	
	return nil
}

// Clean old entries periodically
func (rl *RateLimiter) Cleanup() {
	now := time.Now()
	for peerID, l := range rl.limits {
		if now.Sub(l.lastReset) > RateLimitWindow*2 {
			delete(rl.limits, peerID)
		}
	}
}
```

#### 🛠️ MAINTAINABILITY IMPROVEMENTS

**js-peer/src/lib/error-handler.ts**
```typescript
export enum ErrorCode {
  LIBP2P_INIT_FAILED = 'LIBP2P_INIT_FAILED',
  CONNECTION_FAILED = 'CONNECTION_FAILED',
  MESSAGE_SEND_FAILED = 'MESSAGE_SEND_FAILED',
  VALIDATION_ERROR = 'VALIDATION_ERROR',
  RATE_LIMIT_ERROR = 'RATE_LIMIT_ERROR',
  NETWORK_ERROR = 'NETWORK_ERROR'
}

export interface AppError {
  code: ErrorCode
  message: string
  details?: any
  timestamp: number
  recoverable: boolean
}

class ErrorHandler {
  private errors: AppError[] = []
  private maxErrors = 100

  logError(error: AppError): void {
    this.errors.unshift(error)
    if (this.errors.length > this.maxErrors) {
      this.errors.pop()
    }
    
    console.error(`[${error.code}] ${error.message}`, error.details)
  }

  createError(
    code: ErrorCode, 
    message: string, 
    details?: any, 
    recoverable = true
  ): AppError {
    return {
      code,
      message,
      details,
      timestamp: Date.now(),
      recoverable
    }
  }

  handleLibp2pError(error: unknown): AppError {
    if (error instanceof Error) {
      return this.createError(
        ErrorCode.LIBP2P_INIT_FAILED,
        `libp2p initialization failed: ${error.message}`,
        error,
        false
      )
    }
    
    return this.createError(
      ErrorCode.LIBP2P_INIT_FAILED,
      'Unknown libp2p initialization error',
      error,
      false
    )
  }

  getRecentErrors(count = 10): AppError[] {
    return this.errors.slice(0, count)
  }

  clearErrors(): void {
    this.errors = []
  }
}

export const errorHandler = new ErrorHandler()
```

**go-peer/errors/errors.go**
```go
package errors

import (
	"fmt"
	"log"
	"time"
)

type ErrorCode string

const (
	ErrCodeLibp2pInit     ErrorCode = "LIBP2P_INIT_FAILED"
	ErrCodeConnection     ErrorCode = "CONNECTION_FAILED"
	ErrCodeMessageSend    ErrorCode = "MESSAGE_SEND_FAILED"
	ErrCodeValidation     ErrorCode = "VALIDATION_ERROR"
	ErrCodeRateLimit      ErrorCode = "RATE_LIMIT_ERROR"
	ErrCodeNetwork        ErrorCode = "NETWORK_ERROR"
)

type AppError struct {
	Code        ErrorCode `json:"code"`
	Message     string    `json:"message"`
	Details     string    `json:"details,omitempty"`
	Timestamp   time.Time `json:"timestamp"`
	Recoverable bool      `json:"recoverable"`
}

func (e *AppError) Error() string {
	return fmt.Sprintf("[%s] %s: %s", e.Code, e.Message, e.Details)
}

type ErrorHandler struct {
	errors    []AppError
	maxErrors int
}

func NewErrorHandler(maxErrors int) *ErrorHandler {
	return &ErrorHandler{
		errors:    make([]AppError, 0, maxErrors),
		maxErrors: maxErrors,
	}
}

func (eh *ErrorHandler) LogError(code ErrorCode, message string, details error, recoverable bool) *AppError {
	appErr := &AppError{
		Code:        code,
		Message:     message,
		Details:     "",
		Timestamp:   time.Now(),
		Recoverable: recoverable,
	}
	
	if details != nil {
		appErr.Details = details.Error()
	}
	
	// Add to error history
	eh.errors = append([]AppError{*appErr}, eh.errors...)
	if len(eh.errors) > eh.maxErrors {
		eh.errors = eh.errors[:eh.maxErrors]
	}
	
	log.Printf("[ERROR] %s", appErr.Error())
	return appErr
}

func (eh *ErrorHandler) GetRecentErrors(count int) []AppError {
	if count > len(eh.errors) {
		count = len(eh.errors)
	}
	return eh.errors[:count]
}

func (eh *ErrorHandler) ClearErrors() {
	eh.errors = eh.errors[:0]
}

var GlobalErrorHandler = NewErrorHandler(100)
```

#### 🚀 PERFORMANCE IMPROVEMENTS

**js-peer/src/hooks/usePerformanceMonitor.ts**
```typescript
import { useEffect, useRef, useState } from 'react'
import { useLibp2pContext } from '@/context/ctx'

interface PerformanceMetrics {
  connectionCount: number
  messagesSent: number
  messagesReceived: number
  averageLatency: number
  memoryUsage?: number
  lastUpdated: number
}

export function usePerformanceMonitor(interval = 5000) {
  const { libp2p } = useLibp2pContext()
  const [metrics, setMetrics] = useState<PerformanceMetrics>({
    connectionCount: 0,
    messagesSent: 0,
    messagesReceived: 0,
    averageLatency: 0,
    lastUpdated: Date.now()
  })
  
  const metricsRef = useRef({
    messagesSent: 0,
    messagesReceived: 0,
    latencies: [] as number[]
  })

  useEffect(() => {
    const updateMetrics = () => {
      const connections = libp2p.getConnections()
      const avgLatency = metricsRef.current.latencies.length > 0
        ? metricsRef.current.latencies.reduce((a, b) => a + b, 0) / metricsRef.current.latencies.length
        : 0

      // Get memory usage if available
      let memoryUsage: number | undefined
      if ('memory' in performance && 'usedJSHeapSize' in (performance as any).memory) {
        memoryUsage = (performance as any).memory.usedJSHeapSize
      }

      setMetrics({
        connectionCount: connections.length,
        messagesSent: metricsRef.current.messagesSent,
        messagesReceived: metricsRef.current.messagesReceived,
        averageLatency: avgLatency,
        memoryUsage,
        lastUpdated: Date.now()
      })

      // Reset latencies array if too large
      if (metricsRef.current.latencies.length > 100) {
        metricsRef.current.latencies = metricsRef.current.latencies.slice(-50)
      }
    }

    updateMetrics()
    const intervalId = setInterval(updateMetrics, interval)
    
    return () => clearInterval(intervalId)
  }, [libp2p, interval])

  const recordMessageSent = () => {
    metricsRef.current.messagesSent++
  }

  const recordMessageReceived = (latency?: number) => {
    metricsRef.current.messagesReceived++
    if (latency !== undefined) {
      metricsRef.current.latencies.push(latency)
    }
  }

  return {
    metrics,
    recordMessageSent,
    recordMessageReceived
  }
}
```

**go-peer/monitoring/metrics.go**
```go
package monitoring

import (
	"runtime"
	"sync"
	"time"
)

type Metrics struct {
	mu               sync.RWMutex
	ConnectionCount  int       `json:"connection_count"`
	MessagesSent     int64     `json:"messages_sent"`
	MessagesReceived int64     `json:"messages_received"`
	AverageLatency   float64   `json:"average_latency_ms"`
	MemoryUsage      uint64    `json:"memory_usage_bytes"`
	LastUpdated      time.Time `json:"last_updated"`
	
	latencies []float64
}

func NewMetrics() *Metrics {
	return &Metrics{
		latencies: make([]float64, 0, 100),
		LastUpdated: time.Now(),
	}
}

func (m *Metrics) RecordMessageSent() {
	m.mu.Lock()
	defer m.mu.Unlock()
	m.MessagesSent++
}

func (m *Metrics) RecordMessageReceived(latency float64) {
	m.mu.Lock()
	defer m.mu.Unlock()
	
	m.MessagesReceived++
	m.latencies = append(m.latencies, latency)
	
	// Keep only recent latencies
	if len(m.latencies) > 100 {
		m.latencies = m.latencies[50:]
	}
	
	// Calculate average
	if len(m.latencies) > 0 {
		sum := 0.0
		for _, lat := range m.latencies {
			sum += lat
		}
		m.AverageLatency = sum / float64(len(m.latencies))
	}
}

func (m *Metrics) UpdateConnectionCount(count int) {
	m.mu.Lock()
	defer m.mu.Unlock()
	m.ConnectionCount = count
}

func (m *Metrics) Update() {
	m.mu.Lock()
	defer m.mu.Unlock()
	
	var memStats runtime.MemStats
	runtime.ReadMemStats(&memStats)
	m.MemoryUsage = memStats.Alloc
	m.LastUpdated = time.Now()
}

func (m *Metrics) GetSnapshot() Metrics {
	m.mu.RLock()
	defer m.mu.RUnlock()
	
	// Return a copy
	return Metrics{
		ConnectionCount:  m.ConnectionCount,
		MessagesSent:     m.MessagesSent,
		MessagesReceived: m.MessagesReceived,
		AverageLatency:   m.AverageLatency,
		MemoryUsage:      m.MemoryUsage,
		LastUpdated:      m.LastUpdated,
	}
}
```

#### 🧹 CLEANUP IMPROVEMENTS

**FILES_TO_MODIFY:**

**js-peer/package.json** (Dependency cleanup)
```json
{
  "name": "universal-connectivity-browser",
  "scripts": {
    "dev": "next dev --experimental-https",
    "build": "next build",
    "start": "next start",
    "format": "prettier --write src",
    "lint": "prettier . --check && next lint",
    "tsc": "tsc --noEmit -p tsconfig.json",
    "protobuf": "protons src/lib/protobuf/*.proto",
    "audit": "npm audit --audit-level moderate",
    "clean": "rm -rf .next node_modules/.cache",
    "analyze": "ANALYZE=true npm run build"
  },
  "dependencies": {
    "@chainsafe/libp2p-gossipsub": "^14.1.0",
    "@chainsafe/libp2p-noise": "^16.0.0",
    "@chainsafe/libp2p-yamux": "^7.0.1",
    "@headlessui/react": "^2.0.1",
    "@heroicons/react": "^2.1.3",
    "@libp2p/bootstrap": "^11.0.10",
    "@libp2p/circuit-relay-v2": "^3.1.0",
    "@libp2p/identify": "^3.0.10",
    "@libp2p/logger": "^5.1.3",
    "@libp2p/ping": "^2.0.10",
    "@libp2p/pubsub-peer-discovery": "^11.0.0",
    "@libp2p/webrtc": "^5.0.16",
    "@libp2p/websockets": "^9.0.11",
    "@libp2p/webtransport": "^5.0.16",
    "@multiformats/multiaddr": "^12.3.1",
    "clsx": "^2.1.1",
    "debug": "^4.3.7",
    "it-length-prefixed": "^9.1.0",
    "it-map": "^3.1.1",
    "it-pipe": "^3.0.1",
    "it-protobuf-stream": "^1.1.5",
    "libp2p": "^2.2.1",
    "next": "14.2.13",
    "protons-runtime": "^5.5.0",
    "react": "18.3.1",
    "react-18-blockies": "^1.0.6",
    "react-dom": "18.3.1",
    "uint8arrays": "^5.1.0",
    "usehooks-ts": "^3.1.0",
    "zod": "^3.22.4"
  },
  "devDependencies": {
    "@types/node": "20.14.8",
    "@types/react": "18.3.3",
    "@types/react-dom": "18.3.0",
    "@next/bundle-analyzer": "^14.2.13",
    "autoprefixer": "^10.4.19",
    "eslint": "8.57.0",
    "eslint-config-next": "14.2.3",
    "eslint-plugin-security": "^1.7.1",
    "postcss": "^8.4.38",
    "prettier": "3.4.2",
    "protons": "^7.6.0",
    "tailwindcss": "^3.4.3",
    "typescript": "5.4.5"
  }
}
```

**go-peer/main.go** (Cleanup and improvements)
```go
package main

import (
	"context"
	"crypto/tls"
	"flag"
	"fmt"
	"io"
	"log"
	"os"
	"os/signal"
	"sync"
	"syscall"
	"time"

	"github.com/libp2p/go-libp2p"
	dht "github.com/libp2p/go-libp2p-kad-dht"
	pubsub "github.com/libp2p/go-libp2p-pubsub"
	"github.com/libp2p/go-libp2p/core/host"
	"github.com/libp2p/go-libp2p/core/network"
	"github.com/libp2p/go-libp2p/core/peer"
	"github.com/libp2p/go-libp2p/p2p/discovery/mdns"
	"github.com/libp2p/go-libp2p/p2p/discovery/routing"
	discovery "github.com/libp2p/go-libp2p/p2p/discovery/util"
	relayv2 "github.com/libp2p/go-libp2p/p2p/protocol/circuitv2/relay"
	quicTransport "github.com/libp2p/go-libp2p/p2p/transport/quic"
	webrtc "github.com/libp2p/go-libp2p/p2p/transport/webrtc"
	ws "github.com/libp2p/go-libp2p/p2p/transport/websocket"
	webtransport "github.com/libp2p/go-libp2p/p2p/transport/webtransport"
	"github.com/multiformats/go-multiaddr"
	
	// Local packages
	"github.com/libp2p/universal-connectivity/go-peer/errors"
	"github.com/libp2p/universal-connectivity/go-peer/monitoring"
	"github.com/libp2p/universal-connectivity/go-peer/security"
)

const (
	DiscoveryInterval    = time.Hour
	DiscoveryServiceTag  = "universal-connectivity"
	HeartbeatInterval    = 30 * time.Second
	MetricsUpdateInterval = 5 * time.Second
)

var (
	SysMsgChan chan *ChatMessage
	globalMetrics *monitoring.Metrics
	rateLimiter   *security.RateLimiter
	errorHandler  *errors.ErrorHandler
)

func init() {
	globalMetrics = monitoring.NewMetrics()
	rateLimiter = security.NewRateLimiter()
	errorHandler = errors.NewErrorHandler(100)
}

func main() {
	// Setup graceful shutdown
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	
	c := make(chan os.Signal, 1)
	signal.Notify(c, os.Interrupt, syscall.SIGTERM)
	
	go func() {
		<-c
		log.Println("Shutting down gracefully...")
		cancel()
	}()

	if err := run(ctx); err != nil {
		errorHandler.LogError(errors.ErrCodeLibp2pInit, "Application failed", err, false)
		os.Exit(1)
	}
}

func run(ctx context.Context) error {
	// Parse flags
	nickname := flag.String("nick", "", "nickname to use in chat. will be generated if empty")
	roomName := flag.String("room", "libp2p-demo", "name of chat room to join")
	listenF := flag.Int("listen", 0, "wait for incoming connections")
	target := flag.String("d", "", "target peer to dial")
	insecure := flag.Bool("insecure", false, "use an unenc
```

## Next Steps

1. Review the generated code carefully
2. Test the implementation:
   - For JavaScript: `cd js-peer && npm run dev`
   - For Go: `cd go-peer && go run .`
   - For Rust: `cd rust-peer && cargo run`
3. Make any necessary adjustments
4. Test peer connectivity and messaging
