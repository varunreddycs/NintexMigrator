# Mapping Reference

| Nintex Action | Power Automate Scaffold Target | Support Status | Confidence | Manual Review | Notes |
|---|---|---|---|---|---|
| Set Variable | SetVariable | Supported | 0.95 | No | Translate to variable assignment model. |
| Build String | Compose | Supported | 0.92 | No | May also map to append-string variable pattern. |
| Send Notification | SendEmailV2 | Supported | 0.88 | Yes | Connector and sender identity are tenant-specific. |
| Send Email | SendEmailV2 | Supported | 0.88 | Yes | Validate mailbox and anti-spoofing constraints. |
| Create Item | SharePointCreateItem | Supported | 0.85 | Yes | Requires list/site references and field mapping validation. |
| Update Item | SharePointUpdateItem | Supported | 0.85 | Yes | Item id and field names vary by environment. |
| Condition | If | Supported | 0.90 | Yes | Translate expression syntax manually when complex. |
| Run If | If | Supported | 0.90 | Yes | Branch logic may need explicit rewrite. |
| Query List | SharePointGetItems | Supported | 0.80 | Yes | OData filters and pagination tuning usually required. |
| Log to History | Compose | Partial | 0.70 | Yes | No direct equivalent; define logging strategy. |
| Assign Task | StartAndWaitForApproval | Partial | 0.65 | Yes | Task forms and escalation behavior not equivalent. |
| Pause / Delay | Delay | Supported | 0.95 | No | Confirm duration expression syntax. |
| Web Request / Call HTTP endpoint | Http | Supported | 0.82 | Yes | Auth, headers, retries, and endpoint governance required. |

## Unsupported or Complex Constructs

- FlexiTask
- StateMachine
- TaskForm variants
- Custom action implementations

These should be captured in report and reimplemented using explicit patterns in Power Automate, child flows, custom connectors, or Azure services.
