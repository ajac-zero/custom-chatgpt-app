# Custom ChatGPT App Template

This repo holds a fully functional custom ChatGPT app. It is meant to be a starting point with all the boilerplate set up so you can start creating your own ChatGPT apps!

## Pre-requisites

1. This repo uses [mise](https://mise.jdx.dev/) as a dev env manager. `mise` will take care of installing `uv` and `node`, which are both required for running the app.
2. You will also need [ngrok](https://ngrok.com/) to connect your app to the ChatGPT web app.

## Getting Started

Step 0: Run `mise trust` so mise can access this repo's `mise.toml` file.

Step 1: Run `mise dev` to start the app with hot-reload.

Step 2: In another terminal window, run `ngrok http 8000` to expose your app to the internet. Copy the url value for `Forwarding`. Then, in [ChatGPT](https://chatgpt.com/) go to `Setting` > `Apps & Connectors` > `Create`. You can register your developer server with `{ngrok_url}/mcp`.

Step 3: Start coding! Any changes to the backend will reload the server. If you make changes to the frontend components, run `mise build` to rebuild them, this will also trigger a reload from the server. Within ChatGPT, you will need to go to `Setting` > `Apps & Connectors` > `{your_connector}` and press `refresh`.
