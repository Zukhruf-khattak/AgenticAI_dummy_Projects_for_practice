import React, { useState, useRef, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { sendStreamingChatMessage } from '../services/api';
import PropertyCard from './PropertyCard';

const DEFAULT_PROMPTS = [
  'Property in Abbottabad with parking',
  '10 Marla house in Peshawar under 3 crore',
  'Apartment in Mardan under 1 crore',
  'What documents are required to buy a house in KPK?',
  'What should I verify before buying property?',
  'Tell me about KPK-PROP-00003',
];

const SOURCE_TITLE_MAP = {
  'property_buying_guide.md': 'Property Buying Guide',
  'property_documents.md': 'Property Documents Guide',
  'property_verification.md': 'Property Verification Guide',
  'property_types.md': 'Property Types Guide',
  'kpk_property_guidelines.md': 'KPK Property Guidelines',
};

function formatSourceTitle(rawSource) {
  if (!rawSource) return 'Knowledge Guide';
  let cleaned = String(rawSource).trim().replace(/^•\s*/, '').replace(/^\*\s*/, '').replace(/^-+\s*/, '');

  const parenMatch = cleaned.match(/\(([^)]+\.md)\)/);
  if (parenMatch && SOURCE_TITLE_MAP[parenMatch[1]]) {
    return SOURCE_TITLE_MAP[parenMatch[1]];
  }

  const mdMatch = cleaned.match(/([a-zA-Z0-9_\-]+\.md)/);
  if (mdMatch && SOURCE_TITLE_MAP[mdMatch[1]]) {
    return SOURCE_TITLE_MAP[mdMatch[1]];
  }

  cleaned = cleaned.replace(/\*\*/g, '').replace(/`/g, '').replace(/\([^)]*\)/g, '').trim();
  if (cleaned.endsWith('.md')) {
    cleaned = cleaned.slice(0, -3);
  }
  return cleaned.replace(/[_\-]/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase()) || 'Property Guide';
}

function renderInlineText(text, keyPrefix = '', isLastBlock = false, isStreaming = false) {
  if (!text && !isStreaming) return null;

  const tokenRegex = /(\[?KPK-PROP-\d{5}\]?|\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g;
  const parts = [];
  let lastIndex = 0;
  let match;

  while ((match = tokenRegex.exec(text || '')) !== null) {
    if (match.index > lastIndex) {
      parts.push(text.substring(lastIndex, match.index));
    }

    const token = match[1];

    if (/^\[?KPK-PROP-\d{5}\]?$/.test(token)) {
      const cleanId = token.replace(/[\[\]]/g, '');
      parts.push(
        <Link
          key={`${keyPrefix}-prop-${match.index}`}
          to={`/properties/${encodeURIComponent(cleanId)}`}
          className="property-link-badge"
          title={`View details for ${cleanId}`}
        >
          <span>{cleanId}</span>
          <span style={{ fontSize: '0.75rem' }}>&rarr;</span>
        </Link>
      );
    } else if (token.startsWith('**') && token.endsWith('**')) {
      parts.push(
        <strong key={`${keyPrefix}-b-${match.index}`}>
          {token.slice(2, -2)}
        </strong>
      );
    } else if (token.startsWith('*') && token.endsWith('*')) {
      parts.push(
        <em key={`${keyPrefix}-i-${match.index}`}>
          {token.slice(1, -1)}
        </em>
      );
    } else if (token.startsWith('`') && token.endsWith('`')) {
      parts.push(
        <code key={`${keyPrefix}-c-${match.index}`} className="chat-code-inline">
          {token.slice(1, -1)}
        </code>
      );
    } else {
      parts.push(token);
    }

    lastIndex = match.index + token.length;
  }

  if (text && lastIndex < text.length) {
    parts.push(text.substring(lastIndex));
  }

  if (isLastBlock && isStreaming) {
    parts.push(<span key={`${keyPrefix}-cursor`} className="chat-streaming-cursor" />);
  }

  return parts.length > 0 ? parts : text;
}

function FormattedAssistantMessage({ text, isStreaming = false, status = null, sources = null, properties = null }) {
  // If streaming and no text received yet, render status indicator
  if (isStreaming && (!text || !text.trim())) {
    return (
      <div className="chat-status-indicator">
        <div className="dot-pulse-indicator">
          <span className="dot" />
          <span className="dot" />
          <span className="dot" />
        </div>
        <span className="chat-status-text">
          {status || 'Understanding your request...'}
        </span>
      </div>
    );
  }

  if (!text) return null;

  // Split lines and separate answer from sources section
  const allLines = text.split('\n');
  const answerLines = [];
  const parsedSources = [];
  let inSourcesSection = false;

  for (let i = 0; i < allLines.length; i++) {
    const rawLine = allLines[i];
    const trimmed = rawLine.trim();

    if (
      trimmed.startsWith('**Sources**') ||
      trimmed.startsWith('**Source:**') ||
      trimmed.startsWith('Sources:') ||
      trimmed.startsWith('Source:') ||
      trimmed.startsWith('**Source**')
    ) {
      inSourcesSection = true;
      const inlineSources = trimmed.replace(/^\*\*Sources?\*\*:?|Sources?:?/i, '').trim();
      if (inlineSources) {
        const parts = inlineSources.replace(/`/g, '').split(/,\s*/);
        parts.forEach((p) => {
          if (p.trim()) parsedSources.push(p.trim());
        });
      }
      continue;
    }

    if (inSourcesSection) {
      if (trimmed) {
        const clean = trimmed.replace(/^•\s*|^-\s*|^\*\s*/, '').trim();
        if (clean) {
          if (clean.includes(',')) {
            clean.split(',').forEach((s) => s.trim() && parsedSources.push(s.trim()));
          } else {
            parsedSources.push(clean);
          }
        }
      }
    } else {
      answerLines.push(rawLine);
    }
  }

  // Combine passed sources prop and parsed sources
  const finalSourcesList = [];
  if (Array.isArray(sources)) {
    sources.forEach((s) => {
      const title = typeof s === 'object' ? s.title || s.source : String(s);
      if (title) finalSourcesList.push(formatSourceTitle(title));
    });
  }
  parsedSources.forEach((s) => {
    finalSourcesList.push(formatSourceTitle(s));
  });

  const uniqueSources = Array.from(new Set(finalSourcesList)).filter(Boolean);

  // Render answer blocks
  const renderedBlocks = [];
  const totalAnswerLines = answerLines.length;

  answerLines.forEach((line, idx) => {
    const trimmed = line.trim();
    const isLast = idx === totalAnswerLines - 1;

    if (!trimmed) {
      renderedBlocks.push(
        <div key={`sp-${idx}`} style={{ height: '0.35rem' }}>
          {isLast && isStreaming && <span className="chat-streaming-cursor" />}
        </div>
      );
      return;
    }

    // Blockquote
    if (trimmed.startsWith('>')) {
      const quoteText = trimmed.replace(/^>\s*/, '');
      renderedBlocks.push(
        <blockquote key={`bq-${idx}`} className="chat-blockquote">
          {renderInlineText(quoteText, `bq-${idx}`, isLast, isStreaming)}
        </blockquote>
      );
      return;
    }

    // Headings
    if (trimmed.startsWith('### ')) {
      renderedBlocks.push(
        <h4 key={`h4-${idx}`} className="chat-heading-4">
          {renderInlineText(trimmed.replace(/^###\s*/, ''), `h4-${idx}`, isLast, isStreaming)}
        </h4>
      );
      return;
    }
    if (trimmed.startsWith('## ')) {
      renderedBlocks.push(
        <h3 key={`h3-${idx}`} className="chat-heading-3">
          {renderInlineText(trimmed.replace(/^##\s*/, ''), `h3-${idx}`, isLast, isStreaming)}
        </h3>
      );
      return;
    }
    if (trimmed.startsWith('# ')) {
      renderedBlocks.push(
        <h2 key={`h2-${idx}`} className="chat-heading-2">
          {renderInlineText(trimmed.replace(/^#\s*/, ''), `h2-${idx}`, isLast, isStreaming)}
        </h2>
      );
      return;
    }

    // Numbered list items (e.g. "1. Ownership Documents")
    const numMatch = trimmed.match(/^(\d+)\.\s*(.*)/);
    if (numMatch) {
      renderedBlocks.push(
        <div key={`num-${idx}`} className="chat-numbered-item">
          <span className="chat-num-badge">{numMatch[1]}.</span>
          <div style={{ flex: 1 }}>
            {renderInlineText(numMatch[2], `num-${idx}`, isLast, isStreaming)}
          </div>
        </div>
      );
      return;
    }

    // Bullet items (e.g. "• item" or "- item" or "* item")
    const bulletMatch = trimmed.match(/^[•\-\*]\s+(.*)/);
    if (bulletMatch) {
      renderedBlocks.push(
        <div key={`bul-${idx}`} className="chat-list-item">
          <span className="chat-list-bullet">•</span>
          <div style={{ flex: 1 }}>
            {renderInlineText(bulletMatch[1], `bul-${idx}`, isLast, isStreaming)}
          </div>
        </div>
      );
      return;
    }

    // Standard paragraph
    renderedBlocks.push(
      <p key={`p-${idx}`} className="chat-paragraph">
        {renderInlineText(line, `p-${idx}`, isLast, isStreaming)}
      </p>
    );
  });

  return (
    <div className="chat-markdown">
      {renderedBlocks}

      {/* Visually secondary, polished sources card */}
      {!isStreaming && uniqueSources.length > 0 && (
        <div className="chat-sources-card">
          <div className="chat-sources-header">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2">
              <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20" />
              <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z" />
            </svg>
            <span>Sources</span>
          </div>
          <ul className="chat-sources-list">
            {uniqueSources.map((title, sIdx) => (
              <li key={sIdx} className="chat-source-item">
                <span className="chat-source-dot">•</span>
                <span>{title}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Render matching property cards if returned */}
      {!isStreaming && Array.isArray(properties) && properties.length > 0 && (
        <div className="chat-properties-section" style={{ marginTop: '1.25rem' }}>
          <div style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M3 9.5L12 3l9 6.5V20a1 1 0 01-1 1H4a1 1 0 01-1-1V9.5z" />
              <path d="M9 21V12h6v9" />
            </svg>
            <span>Matching Properties ({properties.length})</span>
          </div>
          <div className="chat-properties-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(240px, 1fr))', gap: '0.85rem' }}>
            {properties.map((prop) => (
              <PropertyCard key={prop.id || prop.property_id} property={prop} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default function ChatBox({ initialPrompt = '' }) {
  const [messages, setMessages] = useState([
    {
      id: 1,
      sender: 'assistant',
      text: "Hi! I'm your KPK Property Assistant.\n\nI can help you search for properties and answer questions about buying, documents, verification, and property-related topics.\n\n• Find a 10 marla house in Peshawar under 3 crore\n• Find a commercial plot in Mardan\n• What documents should I check before buying a house?",
      timestamp: new Date(),
    },
  ]);
  const [input, setInput] = useState(initialPrompt || '');
  const [isStreaming, setIsStreaming] = useState(false);
  const messagesContainerRef = useRef(null);
  const abortRef = useRef(null);

  // Dedicated Auto-Scroll: Scrolls ONLY the messages container smoothly
  const scrollToBottom = (smooth = true) => {
    if (messagesContainerRef.current) {
      const container = messagesContainerRef.current;
      // If user hasn't scrolled far up, auto-scroll smoothly to bottom
      const isNearBottom = container.scrollHeight - container.scrollTop - container.clientHeight < 200;
      if (isNearBottom || !smooth) {
        container.scrollTo({
          top: container.scrollHeight,
          behavior: smooth ? 'smooth' : 'auto',
        });
      }
    }
  };

  useEffect(() => {
    const timer = setTimeout(() => {
      scrollToBottom(true);
    }, 25);
    return () => clearTimeout(timer);
  }, [messages, isStreaming]);

  useEffect(() => {
    if (initialPrompt && initialPrompt.trim()) {
      handleSend(initialPrompt);
    }
  }, [initialPrompt]);

  const handleSend = async (queryToSend = null) => {
    const textToSend = typeof queryToSend === 'string' ? queryToSend : input;
    if (!textToSend || !textToSend.trim() || isStreaming) return;

    const userQuery = textToSend.trim();
    const userMsg = {
      id: Date.now(),
      sender: 'user',
      text: userQuery,
      timestamp: new Date(),
    };

    const assistantMsgId = Date.now() + 1;
    const assistantMsg = {
      id: assistantMsgId,
      sender: 'assistant',
      text: '',
      isStreaming: true,
      status: 'Understanding your request...',
      timestamp: new Date(),
    };

    // Update message state and clear input immediately
    setMessages((prev) => [...prev, userMsg, assistantMsg]);
    setInput('');
    setIsStreaming(true);

    const controller = new AbortController();
    abortRef.current = controller;

    try {
      await sendStreamingChatMessage(
        userQuery,
        {
          onStatus: (statusText) => {
            setMessages((prev) =>
              prev.map((msg) =>
                msg.id === assistantMsgId ? { ...msg, status: statusText } : msg
              )
            );
          },
          onChunk: (chunkText) => {
            setMessages((prev) =>
              prev.map((msg) =>
                msg.id === assistantMsgId
                  ? {
                      ...msg,
                      text: (msg.text || '') + chunkText,
                      status: null,
                    }
                  : msg
              )
            );
          },
          onDone: (event) => {
            setMessages((prev) =>
              prev.map((msg) =>
                msg.id === assistantMsgId
                  ? {
                      ...msg,
                      text: event.response || msg.text,
                      isStreaming: false,
                      status: null,
                      sources: event.sources,
                      properties: event.properties,
                    }
                  : msg
              )
            );
            setIsStreaming(false);
          },
          onError: (err) => {
            console.error('Chat streaming error:', err);
            setMessages((prev) =>
              prev.map((msg) =>
                msg.id === assistantMsgId
                  ? {
                      ...msg,
                      isStreaming: false,
                      status: null,
                      isError: !msg.text,
                      text: msg.text || "Sorry, I couldn't complete your request. Please try again.",
                    }
                  : msg
              )
            );
            setIsStreaming(false);
          },
        },
        controller.signal
      );
    } catch (err) {
      console.error('Chat error:', err);
      setMessages((prev) =>
        prev.map((msg) =>
          msg.id === assistantMsgId
            ? {
                ...msg,
                isStreaming: false,
                status: null,
                isError: !msg.text,
                text: msg.text || "Sorry, I couldn't complete your request. Please try again.",
              }
            : msg
        )
      );
      setIsStreaming(false);
    }
  };

  const handleStop = () => {
    if (abortRef.current) {
      abortRef.current.abort();
      abortRef.current = null;
    }
    setIsStreaming(false);
    setMessages((prev) =>
      prev.map((msg) =>
        msg.isStreaming ? { ...msg, isStreaming: false, status: null } : msg
      )
    );
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleClearHistory = () => {
    if (isStreaming) {
      handleStop();
    }
    setMessages([
      {
        id: Date.now(),
        sender: 'assistant',
        text: "Hi! I'm your KPK Property Assistant.\n\nI can help you search for properties and answer questions about buying, documents, verification, and property-related topics.\n\n• Find a 10 marla house in Peshawar under 3 crore\n• Find a commercial plot in Mardan\n• What documents should I check before buying a house?",
        timestamp: new Date(),
      },
    ]);
  };

  return (
    <div className="chat-container">
      {/* Header */}
      <div className="chat-header">
        <div className="chat-header-info">
          <div className="chat-avatar">AI</div>
          <div>
            <div className="chat-title">KPK Property Assistant</div>
            <div className="chat-status">
              {isStreaming ? 'Streaming response...' : 'Ready to help'}
            </div>
          </div>
        </div>
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          {isStreaming && (
            <button
              type="button"
              className="btn-stop"
              onClick={handleStop}
              title="Stop generating response"
            >
              ⏹ Stop
            </button>
          )}
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={handleClearHistory}
            title="Clear conversation history"
          >
            Clear Chat
          </button>
        </div>
      </div>

      {/* Scrollable Message List (Dedicated container, does not scroll whole page) */}
      <div className="chat-messages" ref={messagesContainerRef}>
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`chat-message ${msg.sender} ${msg.isError ? 'error' : ''}`}
          >
            <div className="message-bubble">
              {msg.sender === 'assistant' ? (
                <FormattedAssistantMessage
                  text={msg.text}
                  isStreaming={msg.isStreaming}
                  status={msg.status}
                  sources={msg.sources}
                  properties={msg.properties}
                />
              ) : (
                msg.text
              )}
            </div>
          </div>
        ))}
      </div>

      {/* Suggested Quick Prompts */}
      <div className="chat-suggestions-bar">
        <span className="suggestions-bar-label">Try asking:</span>
        <div className="suggestions-bar-chips">
          {DEFAULT_PROMPTS.map((prompt, idx) => (
            <button
              key={idx}
              type="button"
              className="suggestion-chip-sm"
              onClick={() => handleSend(prompt)}
              disabled={isStreaming}
            >
              {prompt}
            </button>
          ))}
        </div>
      </div>

      {/* Input Area */}
      <div className="chat-input-area">
        <form
          className="chat-input-box"
          onSubmit={(e) => {
            e.preventDefault();
            handleSend();
          }}
        >
          <textarea
            className="chat-input chat-textarea"
            rows={1}
            placeholder="Ask about properties, documents, verification, or buying in KPK... (Shift+Enter for newline)"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            disabled={isStreaming}
          />
          {isStreaming ? (
            <button
              type="button"
              className="btn btn-secondary"
              onClick={handleStop}
              style={{ color: 'var(--error)' }}
            >
              Stop
            </button>
          ) : (
            <button
              type="submit"
              className="btn btn-primary"
              disabled={!input.trim()}
            >
              Send
            </button>
          )}
        </form>
      </div>
    </div>
  );
}
