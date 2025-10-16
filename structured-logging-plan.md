# Structured Logging Implementation Plan

## Overview
Implement structured logging for the FastAPI backend using structlog. This plan focuses on creating a robust, production-ready logging system that provides human-friendly output in development and JSON lines in production, with proper request correlation and context management.

## Goals
- **Human-friendly in dev, JSON lines in prod**: Pretty console output for development, structured JSON for production
- **Works with FastAPI/Uvicorn and async**: Full async support with proper context handling
- **Easy to add request/trace IDs and extra context**: User ID, route, status, duration, etc.
- **Production-ready**: Proper redaction, performance considerations, and container-friendly output

## Core Decisions

### 1. Library Choice: structlog ✅ **RECOMMENDED**
**Rationale**: structlog provides first-class structured events, easy context via contextvars, great processors, and dev vs prod renderers. While it adds one dependency, it makes context and JSON formatting painless and plays nicely with async.

**Alternative**: Standard library logging + python-json-logger (minimal deps, good enough, integrates with Uvicorn easily, but adding per-request context is clunkier)

### 2. Output Format & Bridge Strategy
- **Development**: Pretty, colorized console (concise)
- **Production**: One JSON object per line (NDJSON) to stdout (container-friendly)
- **Critical**: Bridge Uvicorn/stdlib → structlog from day one to avoid mixed formats

**Minimal Log Contract (Schema)**:
**Every event must include**:
- `timestamp` (UTC ISO-8601 with Z: 2025-10-15T20:12:03.123Z)
- `level`, `event` (message), `service` (app name), `version`, `env` (local/staging/prod)
- `logger`, `request_id?` (nullable), `trace_id?` (nullable)

**Access events additionally include**:
- `method`, `path`, `status_code`, `duration_ms`
- `client_ip?` (nullable, gated by LOG_CLIENT_IP setting)

### 3. Access Logs Strategy
**Phase 1**: Implement custom access logging middleware early to avoid mixed formats
**Rationale**: If you keep Uvicorn access logs for long, you'll maintain two formats. Move custom access middleware up once basic setup is done, then disable Uvicorn access logs.

### 4. Request/Trace Correlation
**Phase 1**: Use `asgi-correlation-id` for simple per-request correlation IDs
**Phase 1.5**: Add outgoing request correlation helper for HTTP client calls (httpx)
**Phase 3**: Add OpenTelemetry instrumentation for W3C trace context and full observability

### 5. Log Destination
- **Containers/VMs**: stdout/stderr (let the platform collect)
- **Avoid**: Local files/rotation unless on bare metal with no collector
- **Future**: ELK/OpenSearch, Loki/Grafana, or SaaS (Datadog, etc.)

### 6. Redaction & PII Protection
- **Never log**: Passwords, tokens, raw emails, full IPs
- **Redaction processor**: Early in chain (before formatting) for all logs
- **Common patterns**: Authorization, Set-Cookie, X-Api-Key, email (RFC-5322ish regex)
- **Client IP**: Gate behind LOG_CLIENT_IP setting, consider sanitized form (last octet masked)
- **Default**: Enabled in all environments

### 7. Log Levels & Categories
- **DEBUG**: Development only, detailed information
- **INFO**: Normal operations, request lifecycle
- **WARNING**: Expected recoverable issues
- **ERROR**: Exceptions with structured exception info
- **CRITICAL**: System-level failures

### 8. Performance & Noise Management
- **Health check noise**: Explicit paths list (LOG_HEALTH_PATHS=/,/health,/healthz) downgraded to DEBUG
- **Don't stringify**: Huge payloads; log sizes/hashes if needed
- **Structured exceptions**: Include type, message, stack frames
- **Performance goal**: Logging overhead should be negligible relative to request time; revisit with load tests before GA

### 9. Testing Strategy
- **Assert on fields**: Not free-text messages
- **Capture logs**: Use pytest caplog and verify level, event, and key fields
- **Test correlation**: Verify request IDs are properly propagated

## Implementation Plan

### Phase 1 Organization Analysis

**Current Phase 1 Structure Assessment:**

✅ **Well-organized logical flow:**
1. **1.1 Dependencies & Configuration** - Foundation setup
2. **1.2 Request Correlation** - Core correlation functionality
3. **1.3 Basic Logging Integration** - Application integration
4. **1.4 Redaction & Security** - Security and access logging

✅ **Good separation of concerns:**
- Configuration is isolated from correlation logic
- Security/redaction is properly separated
- Each section has clear, testable acceptance criteria

✅ **Proper dependency ordering:**
- Configuration must come before correlation (correlation needs logging setup)
- Basic integration builds on both configuration and correlation
- Security/redaction can be implemented alongside other features

**Recommendation: Keep current organization** - it follows a logical dependency chain and separates concerns appropriately.

### Phase 1: MVP Structured Logging Setup

#### 1.1 Dependencies & Configuration ✅ **COMPLETED**
- [x] Install `structlog` and `asgi-correlation-id` dependencies
- [x] Add logging configuration to Settings class
- [x] Configure structlog with dev/prod renderers (derive LOG_FORMAT from DEBUG by default)
- [x] Set up basic processors (timestamp, level, exception info)
- [x] **Bridge Uvicorn/stdlib → structlog** using structlog.stdlib.ProcessorFormatter

**Acceptance Criteria:**
- [x] structlog properly configured with environment-based renderers
- [x] Development shows pretty, colorized output
- [x] Production shows JSON lines to stdout
- [x] Uvicorn, uvicorn.access, uvicorn.error, and fastapi logs routed through structlog
- [x] Basic log levels working (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- [x] Every log event includes service, version, env from settings

**Unit Tests:**
- [x] `test_structlog_configuration()` - Verify structlog setup with proper processors
- [x] `test_renderer_selection()` - Test pretty renderer in DEBUG, JSON in production
- [x] `test_uvicorn_bridge()` - Test Uvicorn logs routed through structlog
- [x] `test_log_levels()` - Test all log levels (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- [x] `test_metadata_inclusion()` - Test service, version, env included in every log event
- [x] `test_settings_integration()` - Test logging configuration from Settings class

**Environment Variables:**
```bash
# Logging Configuration
LOG_LEVEL=INFO
LOG_FORMAT=auto  # auto (derived from DEBUG), json, pretty
LOG_CLIENT_IP=false  # Gate client IP logging for PII compliance
LOG_HEALTH_PATHS=/,/health,/healthz  # Paths to downgrade to DEBUG
```

#### 1.2 Request Correlation ✅ **COMPLETED**
- [x] Add `asgi-correlation-id` middleware to FastAPI app
- [x] Configure correlation ID generation and propagation
- [x] Add request ID to all log events automatically
- [x] Test correlation ID propagation across async boundaries

**Acceptance Criteria:**
- [x] Every request gets a unique correlation ID
- [x] Correlation ID appears in all log events for that request
- [x] Correlation ID works across async function calls
- [x] Correlation ID is returned in response headers (optional)

**Unit Tests:**
- [x] `test_correlation_id_generation()` - Test unique correlation ID per request
- [x] `test_correlation_id_in_logs()` - Test correlation ID appears in all log events
- [x] `test_correlation_id_async_propagation()` - Test correlation ID works across async calls
- [x] `test_correlation_id_response_header()` - Test correlation ID in response headers
- [x] `test_correlation_id_uniqueness()` - Test correlation IDs are unique across requests

#### 1.3 Basic Logging Integration
- [ ] Replace print statements with structured logging
- [ ] Add startup/shutdown logs in lifespan context
- [ ] Log configuration on startup (app name, version, debug mode, CORS origins)
- [ ] Add error logging for exceptions
- [ ] **Add outgoing request correlation helper** for HTTP client calls

**Acceptance Criteria:**
- [ ] Startup log includes app metadata and configuration
- [ ] Shutdown log confirms clean shutdown
- [ ] Exceptions are logged with structured information
- [ ] No print statements remain in codebase
- [ ] Outgoing HTTP requests include correlation ID in headers

**Unit Tests:**
- [ ] `test_startup_logging()` - Test startup log includes app metadata and configuration
- [ ] `test_shutdown_logging()` - Test shutdown log confirms clean shutdown
- [ ] `test_exception_logging()` - Test exceptions logged with structured information
- [ ] `test_no_print_statements()` - Test no print statements remain in codebase
- [ ] `test_outgoing_correlation()` - Test outgoing HTTP requests include correlation ID
- [ ] `test_lifespan_integration()` - Test logging integration with FastAPI lifespan

#### 1.4 Redaction & Security
- [ ] Implement redaction processor early in chain (before formatting)
- [ ] Configure common redaction patterns (Authorization, Set-Cookie, X-Api-Key, emails)
- [ ] Test redaction works correctly
- [ ] Document redaction patterns
- [ ] **Optionally implement custom access middleware** to avoid mixed formats

**Acceptance Criteria:**
- [ ] Authorization headers are redacted
- [ ] Set-Cookie headers are redacted
- [ ] X-Api-Key headers are redacted
- [ ] Email addresses are redacted (RFC-5322ish regex)
- [ ] Redaction patterns are configurable
- [ ] No sensitive data appears in logs
- [ ] Custom access logs include method, path, status, duration, request_id

**Unit Tests:**
- [ ] `test_authorization_redaction()` - Test Authorization headers are redacted
- [ ] `test_set_cookie_redaction()` - Test Set-Cookie headers are redacted
- [ ] `test_api_key_redaction()` - Test X-Api-Key headers are redacted
- [ ] `test_email_redaction()` - Test email addresses are redacted (RFC-5322ish regex)
- [ ] `test_redaction_configurability()` - Test redaction patterns are configurable
- [ ] `test_no_sensitive_data_leakage()` - Test no sensitive data appears in logs
- [ ] `test_custom_access_logging()` - Test custom access logs include required fields

### Phase 2: Enhanced Features

#### 2.1 Health Check & Context Management
- [ ] Implement health path downscaling to DEBUG
- [ ] Add context helpers for user_id/route (once auth exists)
- [ ] Enhance context management for async boundaries

**Acceptance Criteria:**
- [ ] Health check paths are logged at DEBUG level
- [ ] Context helpers are available for user_id and route info
- [ ] Context survives async function calls and background tasks

#### 2.2 Performance & Monitoring
- [ ] Add performance monitoring for logging overhead
- [ ] Implement log sampling for high-volume endpoints (if needed)
- [ ] Optimize JSON serialization
- [ ] Test logging performance under load

**Acceptance Criteria:**
- [ ] Logging overhead is measured and documented
- [ ] High-volume endpoints can be sampled if needed
- [ ] JSON serialization is optimized
- [ ] Performance tests establish baseline

### Phase 3: Production Readiness

#### 3.1 OpenTelemetry Integration
- [ ] Add OpenTelemetry instrumentation (optional)
- [ ] Implement W3C trace context
- [ ] Add trace_id and span_id to logs via OTel processors
- [ ] Configure trace correlation

**Acceptance Criteria:**
- [ ] Logs include trace_id and span_id when OTel is enabled
- [ ] W3C trace context is properly propagated
- [ ] Logs correlate with traces and metrics
- [ ] OpenTelemetry integration is optional and non-intrusive

#### 3.2 Monitoring & Alerting
- [ ] Add log metrics (error rates, response times)
- [ ] Implement log-based alerting rules
- [ ] Configure log aggregation (ELK, Loki, or SaaS)
- [ ] Add automated log analysis and anomaly detection

**Acceptance Criteria:**
- [ ] Error rates are tracked and logged
- [ ] Response time metrics are available
- [ ] Log aggregation is configured
- [ ] Alerting rules are in place

## File Structure

```
backend/
├── app/
│   ├── logging/
│   │   ├── __init__.py          # Logging configuration
│   │   ├── config.py            # structlog setup
│   │   ├── middleware.py        # Access logging middleware
│   │   ├── processors.py        # Custom processors
│   │   └── redaction.py         # PII redaction
│   ├── main.py                  # Updated with logging middleware
│   └── settings.py              # Updated with logging settings
├── tests/
│   ├── test_logging.py          # Logging configuration tests
│   ├── test_middleware.py       # Access logging tests
│   └── test_redaction.py        # Redaction tests
└── pyproject.toml               # Updated with logging dependencies
```

## Dependencies

```toml
# pyproject.toml additions
[tool.poetry.dependencies]
structlog = "^23.2.0"
asgi-correlation-id = "^1.0.0"

[tool.poetry.group.dev.dependencies]
pytest-structlog = "^0.6.0"  # For testing structured logs
```

## Environment Variables

```bash
# Logging Configuration
LOG_LEVEL=INFO                    # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FORMAT=auto                   # auto (derived from DEBUG), json, pretty
LOG_CLIENT_IP=false               # Gate client IP logging for PII compliance
LOG_HEALTH_PATHS=/,/health,/healthz  # Paths to downgrade to DEBUG
LOG_CORRELATION_ID_HEADER=X-Request-ID  # Header name for correlation ID
LOG_REDACTION_ENABLED=true        # Enable PII redaction (default: true)
```

## Testing Strategy

### Phase 1 MVP Tests (Focus on these first)

**Configuration & Setup (6 tests):**
- [ ] `test_structlog_configuration()` - Verify structlog setup with proper processors
- [ ] `test_renderer_selection()` - Test pretty renderer in DEBUG, JSON in production
- [ ] `test_uvicorn_bridge()` - Test Uvicorn logs routed through structlog
- [ ] `test_log_levels()` - Test all log levels (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- [ ] `test_metadata_inclusion()` - Test service, version, env included in every log event
- [ ] `test_settings_integration()` - Test logging configuration from Settings class

**Request Correlation (5 tests):**
- [ ] `test_correlation_id_generation()` - Test unique correlation ID per request
- [ ] `test_correlation_id_in_logs()` - Test correlation ID appears in all log events
- [ ] `test_correlation_id_async_propagation()` - Test correlation ID works across async calls
- [ ] `test_correlation_id_response_header()` - Test correlation ID in response headers
- [ ] `test_correlation_id_uniqueness()` - Test correlation IDs are unique across requests

**Basic Integration (6 tests):**
- [ ] `test_startup_logging()` - Test startup log includes app metadata and configuration
- [ ] `test_shutdown_logging()` - Test shutdown log confirms clean shutdown
- [ ] `test_exception_logging()` - Test exceptions logged with structured information
- [ ] `test_no_print_statements()` - Test no print statements remain in codebase
- [ ] `test_outgoing_correlation()` - Test outgoing HTTP requests include correlation ID
- [ ] `test_lifespan_integration()` - Test logging integration with FastAPI lifespan

**Redaction & Security (7 tests):**
- [ ] `test_authorization_redaction()` - Test Authorization headers are redacted
- [ ] `test_set_cookie_redaction()` - Test Set-Cookie headers are redacted
- [ ] `test_api_key_redaction()` - Test X-Api-Key headers are redacted
- [ ] `test_email_redaction()` - Test email addresses are redacted (RFC-5322ish regex)
- [ ] `test_redaction_configurability()` - Test redaction patterns are configurable
- [ ] `test_no_sensitive_data_leakage()` - Test no sensitive data appears in logs
- [ ] `test_custom_access_logging()` - Test custom access logs include required fields

**Total Phase 1 Tests: 24 tests**

### Phase 2+ Tests (Add later)
- [ ] `test_context_management()` - Test context variable handling
- [ ] `test_log_levels()` - Test all log levels
- [ ] `test_exception_logging()` - Test structured exception logging
- [ ] `test_outgoing_correlation()` - Test correlation ID in outgoing requests
- [ ] `test_health_path_downgrade()` - Test health paths logged at DEBUG

### Integration Tests
- [ ] `test_logging_in_requests()` - Test logging during HTTP requests
- [ ] `test_async_logging()` - Test logging in async functions
- [ ] `test_middleware_integration()` - Test middleware with FastAPI
- [ ] `test_correlation_across_requests()` - Test correlation ID uniqueness

### Performance Tests (Add when you have baseline workload)
- [ ] `test_logging_performance()` - Measure logging overhead
- [ ] `test_high_volume_logging()` - Test under load
- [ ] `test_json_serialization_performance()` - Test JSON output performance

## Success Criteria

### Phase 1 MVP (Ship this first)
- [x] structlog configured (pretty vs JSON based on DEBUG or LOG_FORMAT) ✅ **1.1 COMPLETE**
- [x] stdlib/uvicorn bridged into structlog (no mixed formats) ✅ **1.1 COMPLETE**
- [x] asgi-correlation-id middleware; request_id included in every event ✅ **1.2 COMPLETE**
- [ ] redaction processor enabled by default
- [x] lifespan logs for startup/shutdown & config summary ✅ **1.1 COMPLETE**
- [ ] (Optionally) custom access middleware and disable Uvicorn access logs
- [x] **Phase 1.1 tests passing** (6/6 configuration tests) ✅ **1.1 COMPLETE**
- [x] **Phase 1.2 tests passing** (5/5 correlation tests) ✅ **1.2 COMPLETE**

### Phase 2 (Soon after)
- [ ] outgoing request correlation (httpx helper)
- [ ] health-path downscaling to DEBUG
- [ ] context helpers (user_id/route) once auth exists
- [ ] Performance baseline established

### Phase 3 (Later)
- [ ] OpenTelemetry traces → add trace_id/span_id into logs
- [ ] aggregation/alerts in your chosen stack
- [ ] Advanced monitoring and alerting

## Future Enhancements

### Advanced Features
- **Log aggregation**: ELK stack, Loki, or SaaS integration
- **Log analysis**: Automated log analysis and anomaly detection
- **Distributed tracing**: Full OpenTelemetry integration
- **Log retention**: Automated log rotation and retention policies
- **Security monitoring**: Log-based security event detection

### Performance Optimizations
- **Async logging**: Fully asynchronous log processing
- **Log batching**: Batch log writes for better performance
- **Compression**: Compress log output for storage efficiency
- **Sampling**: Intelligent log sampling based on request patterns

## Implementation Notes

### Key Design Decisions
- **structlog over stdlib**: Better async support and context management
- **Bridge Uvicorn immediately**: Avoid mixed formats from day one
- **Minimal log contract**: Stable schema for tools and tests
- **JSON in production**: Container-friendly and tool-agnostic
- **Correlation IDs**: Essential for debugging distributed systems
- **PII redaction**: Security-first approach to logging
- **Custom access logs early**: Eliminate mixed formats quickly

### Common Pitfalls to Avoid
- **Mixed formats**: Bridge Uvicorn/stdlib → structlog immediately
- **Wildcard CORS + logging headers**: Can leak tokens
- **Logging request/response bodies**: PII risk and performance impact
- **File logging in containers**: Rotation headaches; use stdout
- **Over-logging**: Performance impact and log noise
- **Under-logging**: Missing critical debugging information
- **Timezone issues**: Use UTC ISO-8601 with Z (2025-10-15T20:12:03.123Z)
- **Duration measurement**: Use monotonic clock for duration_ms
- **Async boundaries**: Verify correlation ID survives background tasks/threadpools

### Best Practices
- **Structured over string**: Always use structured logging
- **Context over repetition**: Use context variables for common fields
- **Security first**: Redact sensitive data by default
- **Performance aware**: Monitor logging overhead
- **Test thoroughly**: Verify log output in tests
- **Document patterns**: Establish logging conventions
- **Version & env from settings**: Include service, version, env in every log
- **Explicit health paths**: Use LOG_HEALTH_PATHS list for clarity
- **Derive format from DEBUG**: Simplify environment variables

## MVP First Checklist (10 Items)

Use this as your issue tracker punch list:

### Phase 1 MVP (Ship this first)
1. [x] **structlog configured** (pretty vs JSON based on DEBUG or LOG_FORMAT) ✅ **COMPLETE**
2. [x] **stdlib/uvicorn bridged into structlog** (no mixed formats) ✅ **COMPLETE**
3. [x] **asgi-correlation-id middleware**; request_id included in every event ✅ **COMPLETE**
4. [ ] **redaction processor enabled by default**
5. [x] **lifespan logs** for startup/shutdown & config summary ✅ **COMPLETE**
6. [ ] **(Optionally) custom access middleware** and disable Uvicorn access logs

### Phase 2 (Soon after)
7. [ ] **outgoing request correlation** (httpx helper)
8. [ ] **health-path downscaling to DEBUG**
9. [ ] **context helpers** (user_id/route) once auth exists

### Phase 3 (Later)
10. [ ] **OpenTelemetry traces** → add trace_id/span_id into logs

## Next Steps

After completing this plan, the logging system will be ready for:
- **Production deployment**: Container-friendly JSON logging
- **Observability**: Integration with monitoring and alerting systems
- **Debugging**: Rich context for troubleshooting issues
- **Compliance**: PII protection and audit trails
- **Scalability**: Performance-optimized for high-volume applications
