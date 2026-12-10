module.exports = {
  apps: [
    {
      name: "ollama",
      script: "ollama",
      args: "serve",
      autorestart: true,
      watch: false,
      max_memory_restart: "2G",
      env: {
        OLLAMA_HOST: "127.0.0.1:11434"
      }
    }
  ]
};
