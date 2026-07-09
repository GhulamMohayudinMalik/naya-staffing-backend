module.exports = {
  apps: [
    {
      name: 'naya-backend',
      script: 'venv/bin/uvicorn' if process.platform !== 'win32' else 'venv\\Scripts\\uvicorn.exe',
      args: 'app.main:app --host 0.0.0.0 --port 8000 --workers 4',
      interpreter: 'none',
      cwd: '/var/www/naya/naya-staffing-backend', // Adjust this to the actual production path
      env: {
        NODE_ENV: 'production',
      },
    },
  ],
};
