# Model Context Protocol (MCP) Research Report

## Summary

The **Model Context Protocol (MCP)** is an open standard and open-source framework introduced by **Anthropic on November 25, 2024**, designed to standardize how artificial intelligence systems (particularly Large Language Models) integrate and share data with external tools, systems, and data sources. MCP provides a universal interface for reading files, executing functions, and handling contextual prompts, addressing the fragmented integration challenge that previously required custom connectors for each data source.

In December 2025, Anthropic donated MCP to the **Agentic AI Foundation (AAIF)**, a directed fund under the Linux Foundation, co-founded by Anthropic, Block, and OpenAI. The protocol has been adopted by major AI providers including OpenAI and Google DeepMind.

---

## Key Findings

### 1. Background & Problem Solved

- **Before MCP**: Developers had to build custom connectors for each data source or tool, resulting in an "N×M" data integration problem
- **Previous solutions**: OpenAI's 2023 "function-calling" API and ChatGPT plugin framework required vendor-specific connectors
- **MCP's approach**: Re-uses message-flow concepts from the Language Server Protocol (LSP) and is transported over **JSON-RPC 2.0**

### 2. Architecture Components

MCP follows a client-server architecture with three main components:

#### MCP Servers
- Handle data access and actions by connecting to databases, APIs, or tools
- Process requests and return results based on client queries
- Provide three types of capabilities: **Resources** (data), **Tools** (actions), and **Prompts** (structured workflows)
- Integrate with services like GitHub, Slack, Google Drive, Postgres, and cloud platforms

#### MCP Clients
- Act as communication bridges between hosts and servers
- Convert user requests into structured protocol messages
- Maintain a 1:1 connection with servers (a host can have multiple clients)
- Manage sessions including timeouts, interruptions, and reconnections

#### MCP Hosts
- Provide the interface where users interact with the AI system
- Coordinate communication between multiple clients and servers
- Handle orchestration logic for end-to-end task processing

### 3. Core Server Features

| Feature | Description | Who Controls It |
|---------|-------------|-----------------|
| **Tools** | Functions that LLMs can actively call to perform actions (write to databases, call APIs, modify files) | Model |
| **Resources** | Passive, read-only data sources providing context (documents, database schemas, API documentation) | Application |
| **Prompts** | Pre-built instruction templates for working with specific tools and resources | User |

### 4. Protocol Specification

- **Base Protocol**: Core JSON-RPC message types
- **Lifecycle Management**: Connection initialization, capability negotiation, and session control
- **Message Types**:
  - **Requests**: Include string/integer ID, method name, and optional parameters
  - **Responses**: Include matching ID with either result or error
  - **Notifications**: One-way messages without ID (no response expected)
- **Batching**: Implementations MAY support sending JSON-RPC batches, but MUST support receiving them

### 5. SDK Support

Official SDKs available in multiple programming languages:
- Python
- TypeScript
- Java
- Kotlin
- C#
- Go
- PHP
- Perl
- Ruby
- Rust
- Swift

### 6. Context Types for AI Agents

MCP helps AI agents manage three types of context:

1. **Ephemeral Context**: Temporary data from current interaction, used only during the task
2. **Session Context**: Short-term information persisting across multiple steps in a workflow
3. **Long-Term Memory**: Stored data for better personalization and continuity

### 7. Early Adopters & Integrations

- **Enterprise**: Block, Apollo
- **Development Tools**: Zed, Replit, Codeium, Sourcegraph
- **Pre-built Servers**: Google Drive, Slack, GitHub, Git, Postgres, Puppeteer

### 8. Client Features

- **Sampling**: Allows servers to request LLM completions through the client
- **Roots**: Root directory lists provided by clients for file system access

### 9. Security Considerations

- Each tool execution requires **explicit user approval**
- Protocol includes **Authorization** framework
- Designed for secure, two-way connections between data sources and AI-powered tools

---

## Technical Implementation Example

Tool definition structure (JSON Schema):
```json
{
  "name": "bookHotel",
  "description": "Book a hotel room for a user",
  "inputSchema": {
    "type": "object",
    "properties": {
      "city": { "type": "string", "description": "City where the hotel is located" },
      "checkIn": { "type": "string", "format": "date", "description": "Check-in date" },
      "checkOut": { "type": "string", "format": "date", "description": "Check-out date" },
      "guests": { "type": "integer", "description": "Number of guests" }
    },
    "required": ["city", "checkIn", "checkOut"]
  }
}
```

Protocol operations for Tools:
- `tools/list`: Discover available tools (returns array of tool definitions)
- `tools/call`: Execute a specific tool (returns execution result)

---

## Sources

1. **Wikipedia - Model Context Protocol**  
   https://en.wikipedia.org/wiki/Model_Context_Protocol

2. **Anthropic - Introducing the Model Context Protocol**  
   https://www.anthropic.com/news/model-context-protocol

3. **Model Context Protocol Official Specification**  
   https://modelcontextprotocol.io/specification/2025-03-26/basic

4. **GeeksforGeeks - Model Context Protocol (MCP)**  
   https://www.geeksforgeeks.org/artificial-intelligence/model-context-protocol-mcp/

5. **WorkOS - Understanding MCP Features Guide**  
   https://workos.com/blog/mcp-features-guide

6. **Model Context Protocol - Server Concepts Documentation**  
   https://modelcontextprotocol.io/docs/learn/server-concepts

7. **GitHub - Model Context Protocol Specification Repository**  
   https://github.com/modelcontextprotocol/modelcontextprotocol

---

*Report generated: Research on Model Context Protocol (MCP)*
