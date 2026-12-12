# SchoolOS Frontend UI/UX Audit

Status: audit complete; implementation intentionally not started.

Scope: `packages/frontend`, including the shared shell, themes, public onboarding, role dashboards, forms, tables, loading states, empty states, and responsive CSS.

This audit preserves the existing React, TypeScript, Vite, CSS, routing, API contracts, authentication, permissions, tenant branding, and real application data. It does not authorize a redesign implementation yet.

## Executive summary

The frontend has a usable foundation: React Router is centralized, `DashboardLayout` composes the shared sidebar and topbar, school logos are loaded from the current user, theme state is centralized in `ThemeProvider`, and reusable loading primitives already exist.

The main UX problem is visual drift. The role dashboards were styled as separate products: admin, teacher, student, parent, and super-admin each introduce their own surface colors, active states, radii, shadows, typography weights, and dark-mode overrides. Public onboarding uses a second, much more decorative design language. The result is functional but not yet a coherent SchoolOS product.

The first redesign should consolidate the global tokens and shell, then migrate one dashboard at a time. It should remove decorative effects from the application chrome while retaining school-specific logos, brand colors where meaningful, and the existing light/dark theme behavior.

## Existing architecture

### Runtime and routing

- `src/main.tsx` mounts the application and theme provider.
- `src/App.tsx` shows `AppInitializationLoader`, then mounts the router.
- `src/router.tsx` owns public routes, onboarding routes, role routes, auth gates, and redirects.
- `src/layout/MainLayout.tsx` provides the route outlet.
- `src/layout/DashboardLayout.tsx` composes `Sidebar`, `Topbar`, and the dashboard content region.
- `src/api/` contains API clients for auth, dashboard, academics, schools, finances, and contact.
- `src/api/storage.ts` owns browser persistence for auth and user/school display data.
- `src/config/env.ts` controls `VITE_API_BASE_URL` and the explicit `VITE_USE_MOCK_DATA` flag.
- `src/mock/` contains development fallback data. It is not the redesign target and must not replace real API data.

### Shared UI already available

- `src/components/cards/StatCard.tsx` and `StatCard.css`
- `src/components/ui/Skeleton.tsx` and `Skeleton.css`
- `src/components/ui/DashboardSkeleton.tsx` and `DashboardSkeleton.css`
- `src/components/ui/SystemLoadingOverlay.tsx` and `SystemLoadingOverlay.css`
- `src/components/ui/AppInitializationLoader.tsx` and `AppInitializationLoader.css`
- `src/components/ui/ThemedCompleteLogo.tsx`
- `src/layout/Sidebar.tsx`, `Sidebar.css`
- `src/layout/Topbar.tsx`, `Topbar.css`
- `src/layout/DashboardLayout.tsx`, `DashboardLayout.css`

These should be strengthened and reused before adding new primitives.

## Audit findings

### 1. Global styles and tokens

Severity: high.

- `src/styles/variables.css:1-75` defines global tokens, but also embeds student-specific tokens and several role-specific dashboard backgrounds. This makes the global contract unclear and encourages page-level overrides.
- The light theme uses a green primary (`#16a34a`), shared button styles use blue (`#2b6cee`), student uses burgundy, parent uses purple, and super-admin/teacher use blue. These are competing product accents rather than one SchoolOS accent plus restrained semantic colors.
- Dark mode repeats the same role-specific color divergence instead of deriving surfaces from a single neutral ramp.
- Spacing tokens stop at 24px and do not cover the larger 32/40/48/64px structural rhythm needed by dashboard layouts.
- Radius tokens are sparse and are bypassed by page CSS values ranging from 8px through 32px and `999px`.
- `src/App.css:9-35` still contains the Vite starter logo animation, drop-shadow hover rules, and unused card/documentation styles. This is dead global styling and a direct AI/starter-template signal.
- Global focus treatment is not established. Individual forms use different blue box-shadow rings, while buttons and links do not have one shared visible `:focus-visible` rule.
- Hard-coded colors are common in layout and page CSS instead of using theme variables. This makes dark-mode parity and school branding difficult to maintain.

### 2. Theme provider and school branding

Severity: medium-high.

- School logo and school name are correctly read through `getCurrentUserDisplay()` in `Sidebar.tsx` and `Topbar.tsx`; this is the right branding boundary to preserve.
- Theme selection is centralized through `ThemeProvider` and `data-theme`, but many component rules use literal light colors and only partial dark overrides. A theme switch therefore changes some surfaces while leaving other role-specific colors behind.
- School-specific branding should remain data-driven and limited to approved accent/mark treatments. It should not cause each role to receive a separate visual language.
- The current brand subtitle in `Sidebar.tsx` uppercases the school code and uses tracked uppercase styling in `Sidebar.css:330-335`. This reduces readability and conflicts with the requested practical tone.

### 3. Sidebar

Severity: high.

- `Sidebar.css:1-303` defines separate sidebar widths and interaction systems for each role: 228-280px for the base and 236-292px for role variants. The shell should have one responsive width contract.
- Navigation rows use multiple gaps, paddings, weights, active colors, radii, and active indicators across roles. The parent variant has a gradient background, translucent active state, purple accent, and inset highlight (`Sidebar.css:177-205`).
- The parent sidebar is visually closer to a dark marketing dashboard than the rest of the application, which makes role switching feel like leaving SchoolOS.
- `Sidebar.tsx:531-561` uses emoji icons (`📊`, `📝`, `📈`) in navigation. These must be replaced with the existing line-icon treatment or removed; decorative emojis are not appropriate for a professional school system.
- The sidebar brand logo is 56px while several topbar logos are 42px. Branding scale should be standardized by context.
- Navigation has no visible, shared keyboard focus treatment in the inspected rules.
- Mobile behavior needs a defined interaction model. The layout switches to a column and reserves bottom space, but the audit should verify whether the sidebar actually becomes a usable mobile navigation rather than remaining a full navigation list.

### 4. Topbar

Severity: high.

- `Topbar.css` has separate role blocks with different heights: 64px for most roles and 72px for parent. The shared token `--topbar-height: 64px` is not the actual contract.
- Parent topbar uses translucent surfaces and `backdrop-filter` (`Topbar.css:181-190`), while super-admin uses a separate translucent white surface. This creates inconsistent depth and potential contrast issues in dark mode.
- Parent student switching uses `min-width: 270px` (`Topbar.css:206`), which is fragile on tablet and mobile widths.
- Navigation, search, avatar, role badge, and icon button styles are scattered across role selectors instead of shared primitives.
- Role labels use uppercase/tracked styling in the parent switch label (`Topbar.css:199-201`). Labels should use sentence case and the same text roles as the rest of the shell.
- Sticky behavior is inconsistent by variant and should be standardized with a documented stacking/focus behavior.

### 5. Dashboard layout and role dashboards

Severity: high.

- `DashboardLayout.css` has a good fluid shell and responsive content padding, but the layout delegates most visual consistency to role-specific page CSS.
- Role dashboard backgrounds are separate tinted surfaces (`variables.css:13-17`, `57-61`) instead of a calm shared neutral page background.
- Admin and super-admin dashboard cards use similar structures but different local CSS, making spacing and loading behavior drift likely.
- Teacher uses a separate stat-card implementation with icon/trend decoration; student and parent use different card systems again. The stat pattern should be standardized as label, value, and contextual change, with icons only when they add meaning.
- Parent dashboard is the most decorative app surface: gradient hero backgrounds, 22-32px radii, multiple large shadows, dark/purple layers, and gradient controls (`ParentDashboard.css:6-220`). This conflicts with a calm administrative interface and makes content hierarchy harder to scan.
- Student dashboard has progress bars and pill-like elements. These should be retained only where the data meaning requires them, with consistent radius and semantic color tokens.
- Super-admin tables and cards use `linear-gradient`, uppercase tracked labels, multiple 10-18px radii, and a 760px minimum table width (`SchoolsTable.css`). Tables need responsive overflow or a deliberate mobile row/card representation.
- Several pages use fixed `min-height` values for hero/card regions. These should be replaced with content-driven sizing plus responsive minimums only where needed.

### 6. Login and onboarding

Severity: high for public experience.

- `NewSchoolFlow.css` is a second visual system: large gradients, blurred glow layers, glass cards, 28px radii, oversized hero type, uppercase tracked labels, colored feature cards, and placeholder skeleton-like mockups. Examples include `NewSchoolFlow.css:71-116`, `369-397`, `551-568`, and `721-727`.
- These effects are classic decorative AI-generated patterns. The onboarding experience should become a clear, school-specific product explanation with one restrained product preview and a quiet neutral surface system.
- Login forms in `Login.tsx` and `SuperAdminLogin.tsx` use emoji characters for email and password icons (`Login.tsx:123-136`, `SuperAdminLogin.tsx:60-77`). Replace them with one consistent line-icon approach.
- Public pages need a shared form field, button, message, and focus contract with the authenticated application.
- Onboarding is split across several pages and local state storage. The visual redesign must preserve the step order and storage behavior while making progress, validation, back navigation, and mobile layout clearer.

### 7. Forms, tables, attendance, academics, and finance

Severity: medium-high.

- Admin create-student, create-teacher, and class-section pages each have local form CSS and local focus rings. Consolidate field labels, controls, errors, helper text, and action rows into shared CSS primitives without changing form behavior.
- Admin fees and reports use large rounded panels and strong shadows (`AdminFees.css:30-35`, `AdminReports.css:33-35`). The visual hierarchy should prioritize the payment form, receipt preview, and report data rather than the panel decoration.
- `SchoolsTable.css` contains a desktop-oriented `min-width: 760px`; verify keyboard focus, horizontal scrolling, column priority, and mobile readability before changing structure.
- Attendance and academics are represented through dashboard/components and API-driven screens, but there is no single documented table/list pattern across the frontend. Define one before further page-specific styling.
- Finance and subscription routes remain routed through the frontend; redesign work must preserve their current route and API behavior.

### 8. Loading, error, and empty states

Severity: medium-high.

- Reusable loading components exist, but there are multiple visual approaches: animated gradient skeletons (`Skeleton.css`, `DashboardSkeleton.css`), a radial-gradient system overlay (`SystemLoadingOverlay.css:9`), and plain text notices in parent/admin screens.
- `SystemLoadingOverlay` uses a large dark decorated surface, which does not match the neutral application shell and can make an ordinary request feel like a blocking system event.
- `DashboardSkeleton.css` and `Skeleton.css` animate shimmer continuously. Keep motion only when it communicates loading, respect reduced-motion, and use one restrained skeleton treatment.
- Empty states are mostly plain strings such as `No students found`, `No classes scheduled`, and `No recent activity available`. Standardize title, explanation, next action, and error distinction while preserving the real-data states.
- Error presentation is inconsistent between inline notices, form messages, and page-level blocks. Define shared semantics and `aria-live` behavior.

### 9. Accessibility and responsive behavior

Severity: high.

- The code includes useful `aria-hidden` and `aria-label` attributes in several public and navigation components, but the focus-visible strategy is not centralized.
- Icon SVGs often use `role="presentation"`, which is correct for decorative icons, but emoji icons and status visuals need equivalent accessible labels or removal.
- Contrast should be rechecked after consolidating role-specific colors, especially muted text, colored active states, parent dark surfaces, and gradient feature cards.
- Responsive media queries exist across many page files, but breakpoints and mobile spacing are not shared. Use a small breakpoint set and test 320px, 768px, 1024px, and wide desktop layouts.
- Avoid fixed-width controls such as the parent student switch and minimum-width tables unless they are inside an intentional horizontal scroll region.
- Preserve keyboard order and focus when replacing navigation, dialogs, tables, and form layouts.

## Reusable component plan

Before creating new components, extend the current primitives and extract only patterns repeated in at least two contexts.

1. `AppShell` contract: existing `DashboardLayout` with one sidebar/topbar sizing and responsive behavior.
2. `BrandBlock`: existing school logo/name treatment in `Sidebar` and `Topbar`.
3. `NavItem`: existing `NavLink` structure with a shared 16/18px line icon box, active state, hover state, disabled state, and focus-visible state.
4. `PageHeader`: shared title, description, actions, and optional context controls.
5. `Button`: consolidate `.button-primary`, `.button-secondary`, sidebar CTA, and page-specific action buttons without changing semantics.
6. `Field`: shared label, input/select/textarea, helper text, error text, and focus treatment.
7. `Panel`/`Card`: shared surface, border, radius, and density variants.
8. `StatCard`: extend the existing card and remove role-specific duplicates where the content pattern is the same.
9. `DataTable`: preserve the existing table data and actions while standardizing header, row, empty, overflow, focus, and mobile behavior.
10. `StatusMessage` and `EmptyState`: unify inline error, success, loading, and no-data presentation.

## Proposed design direction

**Product.** SchoolOS helps school administrators, teachers, parents, students, and super administrators coordinate daily school work in one tenant-aware workspace.

**Character.** Calm, exact, quietly warm.

**World.** A well-organized school office: paper, timetable ink, noticeboards, and clear records rather than a technology showroom.

**Moments.** The dashboard’s real attendance/academic/finance numbers and one carefully composed data table or trend chart; school identity appears through the actual school logo and name.

**Signature.** A small school-context line beside the brand mark, paired with a consistent status dot for live/attention states.

### Token proposal

Use CSS variables in `src/styles/variables.css` as the only shared visual source of truth. Preserve existing school branding by making the accent configurable, but keep surfaces neutral.

- Neutral light: page `#f7f8f7`, card `#ffffff`, raised `#f1f3f1`, primary text `#172019`, secondary `#526057`, muted `#707b73`, hairline `rgba(23,32,25,.10)`.
- Neutral dark: page `#111513`, card `#171c19`, raised `#202722`, primary text `#edf2ee`, secondary `#aab6ad`, muted `#829087`, hairline `rgba(237,242,238,.10)`.
- Accent: retain the real SchoolOS/school accent where available; default to the existing green, but use it only for primary actions, active state, links, and one meaningful data highlight.
- Semantic: toned positive, warning, and negative colors; no gradient semantics.
- Spacing: `4, 8, 12, 16, 20, 24, 32, 40, 48, 64`.
- Controls: 36px compact and 44px touch target; radius 8px.
- Cards: radius 12px; panels 16px only when structurally necessary; no universal pill treatment.
- Shell: sidebar 240-280px, topbar 56-64px, content padding 24-32px desktop and 16px mobile.
- Type: retain the system stack initially, use 400/500/600 only, sentence case, tabular numerals for figures, no tracked uppercase labels.
- Motion: color/background/border/opacity/transform only; one short ease curve; skeleton motion disabled or reduced under `prefers-reduced-motion`.

## Implementation phases

### Phase 0 — Baseline and safety

- Keep this audit as the reference.
- Capture light/dark screenshots at desktop, tablet, and mobile for the landing page, login, one dashboard per role, a form, a table, loading, error, and empty states.
- Confirm real API data remains the default and `VITE_USE_MOCK_DATA` remains opt-in.
- Fix or separately track the existing lint errors; do not mix functional refactors into visual changes.

### Phase 1 — Global design system

- Replace scattered literal colors with neutral, semantic, accent, border, spacing, radius, typography, and focus variables.
- Remove unused Vite starter rules from `App.css`.
- Establish shared `:focus-visible`, button, form message, surface, and reduced-motion rules.
- Preserve `data-theme` and school logo/name behavior.

### Phase 2 — Shared shell

- Consolidate `Sidebar.css` role variants into one shell contract with a restrained role/accent hook.
- Replace emoji navigation icons with existing SVG line icons.
- Consolidate `Topbar.css` variants while retaining parent student switching and role-specific content.
- Define mobile navigation behavior and test keyboard focus, overflow, and safe-area spacing.

### Phase 3 — Dashboard layout and one reference role

- Update `DashboardLayout.css` and `AdminDashboard` first as the reference implementation.
- Standardize page header, stat cards, panels, activity list, quick actions, skeleton, error, and empty states.
- Validate light/dark themes and responsive behavior before migrating other roles.

### Phase 4 — Role dashboards

- Migrate super-admin, teacher, student, and parent dashboards one at a time.
- Preserve role-specific information architecture and permissions while removing separate product palettes and decorative effects.
- Keep each role’s meaningful data emphasis; do not replace real data with mock content.

### Phase 5 — Forms, tables, and public flows

- Consolidate login, signup, onboarding, create-school, create-student, create-teacher, class-section, fees, and reports controls.
- Make tables responsive and accessible without changing data contracts.
- Replace onboarding gradients/glass/glow decoration with a concrete product preview and calm school-office direction.

### Phase 6 — Verification and cleanup

- Run lint, type-check, production build, and focused route checks.
- Test keyboard-only navigation, focus visibility, contrast, reduced motion, and mobile overflow.
- Compare screenshots against the baseline and remove any remaining slop signs from the checklist.

## Verification criteria

- `pnpm frontend:lint` passes, or remaining failures are documented as separate functional issues.
- `pnpm frontend:type-check` passes.
- `pnpm frontend:build` passes.
- No backend files, API contracts, authentication, permissions, tenant isolation, or business logic change.
- Real API data remains the default; mock data remains explicit opt-in only.
- Light and dark themes have equivalent hierarchy and readable contrast.
- All interactive controls have visible keyboard focus and usable hit targets.
- No decorative emojis remain in navigation, labels, login controls, badges, or status UI.
- No hue gradients, colored glows, glass cards, decorative blobs, or arbitrary role-specific shadows remain in the application chrome.
- Sidebar, topbar, tables, forms, dialogs, loading, error, and empty states behave at 320px, 768px, 1024px, and wide desktop widths.
- School-specific logo, name, code, and approved accent behavior remain intact.
- Browser visual verification is pending: the source audit and production build were completed, but no browser screenshot pass was performed in this audit turn.

## Baseline command results

- Frontend production build: passed (`vite build`, 141 modules transformed).
- Frontend lint: failed with 7 existing errors: 5 `react-hooks/set-state-in-effect` findings in dashboard/onboarding files and 2 `react-refresh/only-export-components` findings in `src/router.tsx`.
- Backend: not changed or audited beyond the frontend boundary.

## Approval gate

The recommended first implementation slice is Phase 1, Phase 2, and the AdminDashboard reference migration. No frontend redesign code has been changed in this audit. Approval is required before implementing that slice.

Unslop by @heydamir, CC BY 4.0.
