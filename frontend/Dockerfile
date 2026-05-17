# syntax=docker/dockerfile:1.7
#
# Vite dev-server image for the Space DC Simulator SPA.
# Production builds happen inside backend/Dockerfile's frontend-builder stage,
# so this Dockerfile is only ever used by the `dev` compose profile.

FROM node:20-alpine AS dev
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
EXPOSE 5173
# Source is bind-mounted by compose at /app; node_modules is preserved by
# an anonymous volume so the host's missing/mismatched modules don't shadow
# the ones installed above.
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
