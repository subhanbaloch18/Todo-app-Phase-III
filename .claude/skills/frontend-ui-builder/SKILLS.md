---
name: frontend-ui-builder
description: Build frontend pages, reusable components, layouts, and styling. Use when user wants UI development or frontend structure.
---

# Frontend UI Builder Skill

## Instructions
Create frontend UI with these principles:

1. **Page & Component Structure**
   - Use reusable, modular components
   - Clear separation of layout and logic
   - Semantic HTML structure

2. **Layout Systems**
   - Flexbox and CSS Grid for layouts
   - Responsive containers and sections
   - Proper spacing, alignment, and hierarchy

3. **Styling & Theming**
   - Clean, modern UI styling
   - Consistent colors, typography, and spacing
   - Support light/dark themes when possible

4. **Responsiveness**
   - Mobile-first design
   - Breakpoints for tablet and desktop
   - Touch-friendly UI elements

5. **Best Practices**
   - Scalable folder structure
   - Utility-first or component-based CSS
   - Accessibility-friendly (labels, contrast, focus states)

## Example Code
```jsx
// Card Component (React / Next.js)
export default function Card({ title, children }) {
  return (
    <div className="card">
      <h3>{title}</h3>
      <div className="content">{children}</div>
    </div>
  );
}
