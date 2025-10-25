# Environment

For python project management, use `uv`.
For node project management, use `npm` within the `ui` directory.

# Widgets Guide

Widgets are made up of two components, the frontend react component and the backend python component.

## Frontend Component

The frontend components can be found in `ui/src/components`. Each `tsx` file at the root of this directory will be built by esbuild into `ui/dist`.
Component file names should follow kebab case.
Each component should be create it's own root within the component, with the name of the root being `<component-name>-root`.

Components are styled using TailwindCSS and shadcn. Additional shadcn components can be added via the shadcn cli with `npx`.

Within the component, you can get the `Input` values from the backend via the `useToolInput` hook. Similarly, you can get the `Output` values from the backend via the `useToolOutput` hook. Both hooks can be found in `ui/src/components/use-openai-global.ts`.

Once you make changes, you must run `mise build` to rebuild the frontend components.

Use `ui/src/components/calculator.tsx` as a reference for creating your own frontend component.

## Backend Component

The backend components can be found in `src/custom_chatgpt_app/widgets`. Each python module must initiate their own `Widget` object which uses that components corresponding frontend build from `ui/dist`. The initialized widget object must then be added to the `widgets` list in `custom_chatgpt_app.widgets`.

The `execute` function of the backend should be async with the signature (`Input`) -> `Output`. It should not raise any errors, instead, `Output` should handle returning appropiate error structures that the frontend component can handle.

Use `src/custom_chatgpt_app/widgets/calculator.py` as a reference for creating your own backend component.
