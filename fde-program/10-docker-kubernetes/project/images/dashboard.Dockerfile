# The dashboard of Module 4.   ./build.sh dashboard
# Node.js and 200 MB of packages are needed only to build it. The finished dashboard is a handful of files, and nginx hands them out.
ARG NODE=node:22-alpine
ARG NGINX=nginxinc/nginx-unprivileged:1.30-alpine
FROM ${NODE} AS build
WORKDIR /src
COPY 04-ops-dashboard/project/package.json 04-ops-dashboard/project/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY 04-ops-dashboard/project/ ./
RUN npm run build

FROM ${NGINX}
# The base image is some days or weeks old. Take the repairs that came out since then (Module 13), then stop being root again.
USER root
RUN apk upgrade --no-cache
USER 101
COPY 10-docker-kubernetes/project/images/dashboard.conf /etc/nginx/conf.d/default.conf
COPY --from=build /src/dist /usr/share/nginx/html
EXPOSE 8080
HEALTHCHECK --interval=5s --timeout=3s CMD ["wget", "-q", "-O", "/dev/null", "http://127.0.0.1:8080/healthz"]
