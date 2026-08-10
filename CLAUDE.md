# Website Agent — Design Skills Toolkit

This repo is the foundation for an AI-powered website agent that builds beautiful client websites. The `.claude/skills/` directory contains a curated library of design skills pulled from leading open-source skill repos.

## The System (built)

`system/` is the working pipeline — sheet row → qualified lead → researched brief → StoryBrand copy → composed `site.json` → rendered demo + GHL prompts + QA gates → outreach draft → GHL deployment. Start at `system/README.md`. Strategy and design docs live in `docs/` (strategy v4, AI Studio prompt protocol, GHL system design).

**The invariant:** `site.json` is the single source of truth; every output (demo HTML, GHL page, S0–S6 prompts, Lovable prompt, SPEC, custom values) is a deterministic render of it via `system/bin/sitegen.py`. Never edit a render — edit the model and re-render.

### Pipeline skills (this repo's own)
| Skill | Stage |
|-------|-------|
| `deep-research` | A2 — business brief + category playbooks |
| `lead-qualifier` | A1 — need × value × reachability before any build |
| `site-model` | A6 — compose/validate/render `site.json` |
| `demo-qa` | A7 — four gates + viewport screenshots |
| `prompt-protocol` | A11 — S0–S6 AI Studio sequence + operator console |
| `ghl-deploy` | A10 — snapshot sub-account, media, custom values (API v2) |

### Pipeline agents
`pipeline-researcher`, `pipeline-messaging`, `pipeline-composer`, `pipeline-qa` (`.claude/agents/`). Worked example proving the whole thing: `system/clients/summit-plumbing-denver/` (fictional business).

## Skill Inventory

### Visual Quality & Taste
| Skill | Trigger |
|-------|---------|
| `impeccable` | Detect and fix visual anti-patterns in any webpage |
| `taste-skill` | Apply high aesthetic taste and visual judgment |
| `brutalist-skill` | Brutalist design aesthetic |
| `soft-skill` | Soft, rounded, friendly design |
| `minimalist-skill` | Clean, minimal design |
| `redesign-skill` | Redesign an existing page or component |

### Brand & Identity
| Skill | Trigger |
|-------|---------|
| `brand-guidelines` | Anthropic brand color/typography system |
| `brandkit` | Build or apply a full brand kit |
| `brand` | Apply brand identity rules |
| `theme-factory` | Generate multi-theme color systems |
| `awesome-design-md` | Reference DESIGN.md docs for Warp, Intercom, Shopify, Tesla, Zapier, Lovable, Ollama, BMW M, Mastercard, Wise, Resend, Airbnb, Clay, Vodafone, and more |

### UI/UX & Design Systems
| Skill | Trigger |
|-------|---------|
| `ui-ux-pro-max` | Comprehensive UI/UX design system skill |
| `design` | General design guidance |
| `design-system` | Build or audit a design system with design tokens |
| `ui-styling` | UI styling and CSS best practices |
| `frontend-design` | Frontend visual design patterns |
| `banner-design` | Marketing banner and ad design |
| `slides` | Presentation slide design |

### Animation & Interaction
| Skill | Trigger |
|-------|---------|
| `animate` | Add animations (Emil Kowalski style) |
| `animation-vocabulary` | Animation language and mental models |
| `improve-animations` | Audit and improve existing animations |
| `review-animations` | Review animations against standards |
| `find-animation-opportunities` | Spot where animation adds value |
| `apple-design` | Apple HIG motion and design principles |
| `prototype` | Interactive prototyping |

### UI Component Selection
| Skill | Trigger |
|-------|---------|
| `pick-ui-library` | Choose the right component library |
| `ask-sonner` | Sonner toast notification usage |
| `emil-design-eng` | Emil Kowalski design engineering principles |

### Image & Media Generation
| Skill | Trigger |
|-------|---------|
| `canvas-design` | Canvas-based image generation with bundled fonts |
| `imagegen-frontend-web` | Web-optimized image generation |
| `imagegen-frontend-mobile` | Mobile-optimized image generation |
| `image-to-code-skill` | Convert image mockups to code |
| `algorithmic-art` | Generative/algorithmic visual art |
| `img2threejs` | Convert reference images to Three.js 3D models |

### Output & Tooling
| Skill | Trigger |
|-------|---------|
| `output-skill` | Control output formatting and verbosity |
| `stitch-skill` | Stitch together multi-part designs |
| `web-artifacts-builder` | Build self-contained web artifacts |
| `webapp-testing` | Test web apps with Playwright |
| `playwright-cli` | Drive browsers with Playwright CLI |

## Agent
- `design-review` — Subagent for automated design quality reviews

## Reference Material
- `.claude/skills/awesome-design-md/design-md/` — Brand DESIGN.md files for 15+ world-class products (Warp, Shopify, Tesla, Intercom, Zapier, Lovable, Ollama, BMW M, Mastercard, Wise, Resend, Airbnb, Clay, Vodafone)
