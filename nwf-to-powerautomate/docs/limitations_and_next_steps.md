# Limitations And Next Steps

## Current Limitations

- Parser uses robust heuristics but cannot guarantee full fidelity across all historical Nintex schema variants.
- Custom actions and proprietary plugin actions are preserved as unsupported items, not auto-converted.
- State-machine-like control flow and complex task orchestration are not auto-modeled to equivalent runtime semantics.
- Task forms, approval escalation, reassignment, and delegation edge cases need manual redesign.
- SharePoint environment dependencies (site URLs, lists, content types, permissions) are tenant-specific and intentionally left as placeholders.
- Expression translation is not comprehensive for Nintex formula syntax.

## Real-World Enterprise Risks

- Hidden coupling to SharePoint artifacts that are not version-controlled.
- Mixed authentication models in web request actions.
- Legacy actions relying on deprecated APIs or service accounts.
- Workflows with deep nesting may require decomposition into child flows.

## Version 2 Recommendations

1. Add expression translator module with test fixtures for common Nintex expressions.
2. Add richer schema introspection and parser plugin architecture for variant support.
3. Build connector-aware generator templates (SharePoint, Outlook, HTTP) with optional environment profile inputs.
4. Generate remediation playbooks per unsupported action class.
5. Add diff tool between parsed Nintex intent and generated scaffold semantics.
6. Add optional markdown design docs per branch/condition tree for business validation.
