# Frontend Dockerfile
# Stage 1: build the React app
FROM node:20-alpine AS builder

WORKDIR /app


# REACT_APP_API_URL is passed as a build arg so the final bundle knows
# the backend address at runtime (overridden via docker-compose).
ARG REACT_APP_API_URL=http://localhost:8000
ENV REACT_APP_API_URL=$REACT_APP_API_URL

# CI=false  → prevents react-scripts from treating ESLint warnings as errors
# GENERATE_SOURCEMAP=false → skips source maps (smaller image, faster build)
ENV CI=false
ENV GENERATE_SOURCEMAP=false

# Copy package files first for better layer caching
COPY package.json ./
RUN npm install --legacy-peer-deps

# Copy the rest of the source and build
COPY public/ public/
COPY src/    src/


RUN npm run build

# Stage 2: serve the built files with nginx
FROM nginx:1.27-alpine

# Remove default nginx page
RUN rm -rf /usr/share/nginx/html/*

# Copy the React build output
COPY --from=builder /app/build /usr/share/nginx/html

# Minimal nginx config: forward unknown paths to index.html (SPA routing)
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
