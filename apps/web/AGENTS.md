# Web Application Instructions

- Keep components accessible and keyboard-friendly.
- Use strict TypeScript; do not use `any` to bypass type checking.
- Validate external data with Zod before it enters UI state.
- Keep API access in `lib/api-client.ts` or feature-specific service modules.
- Use server components by default and add client components only when interaction requires them.
- Keep presentation components separate from data-fetching concerns.
