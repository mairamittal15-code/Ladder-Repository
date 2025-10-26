FROM httpd:2.4

# Enable proxy modules
RUN sed -i '/^#\?LoadModule proxy_module/s/^#//g' /usr/local/apache2/conf/httpd.conf || true
RUN sed -i '/^#\?LoadModule proxy_http_module/s/^#//g' /usr/local/apache2/conf/httpd.conf || true
RUN sed -i '/^#\?LoadModule headers_module/s/^#//g' /usr/local/apache2/conf/httpd.conf || true

# Copy our custom config
COPY httpd.conf /usr/local/apache2/conf/httpd.conf

EXPOSE 80
CMD ["httpd-foreground"]
