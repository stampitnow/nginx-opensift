# Use the official Nginx image as base
FROM nginx:1.25-alpine

# Remove default nginx configuration and default.conf
RUN rm /etc/nginx/nginx.conf /etc/nginx/conf.d/default.conf

# Copy custom nginx configuration
COPY nginx.conf /etc/nginx/nginx.conf

# Copy static website files
COPY index.html /usr/share/nginx/html/
COPY about.html /usr/share/nginx/html/
COPY style.css /usr/share/nginx/html/

# Create necessary directories for OpenShift compatibility
RUN mkdir -p /var/cache/nginx/client_temp && \
    mkdir -p /var/cache/nginx/proxy_temp && \
    mkdir -p /var/cache/nginx/fastcgi_temp && \
    mkdir -p /var/cache/nginx/uwsgi_temp && \
    mkdir -p /var/cache/nginx/scgi_temp && \
    mkdir -p /var/log/nginx && \
    mkdir -p /var/run && \
    touch /var/run/nginx.pid

# Set ownership to nginx user
RUN chown -R nginx:0 /usr/share/nginx/html && \
    chown -R nginx:0 /var/cache/nginx && \
    chown -R nginx:0 /var/log/nginx && \
    chown -R nginx:0 /var/run/nginx.pid && \
    chown -R nginx:0 /etc/nginx

# OpenShift runs containers using an arbitrary UID in the root group (GID 0)
# Make directories writable by the root group
RUN chmod -R g+rwX /usr/share/nginx/html && \
    chmod -R g+rwX /var/cache/nginx && \
    chmod -R g+rwX /var/log/nginx && \
    chmod -R g+rwX /var/run && \
    chmod -R g+rX /etc/nginx

# Switch to non-root user (OpenShift will override the UID but keep the GID)
USER nginx

# Expose port 8080 (OpenShift default)
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD wget --quiet --tries=1 --spider http://localhost:8080/health || exit 1

# Start nginx
CMD ["nginx", "-g", "daemon off;"]
