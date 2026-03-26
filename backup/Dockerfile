FROM alpine:latest

RUN apk add --no-cache sqlite

COPY backup.sh /backup.sh
RUN chmod +x /backup.sh

# Cron toutes les 12h : 00h et 12h
RUN echo '0 0,12 * * * /backup.sh >> /var/log/backup.log 2>&1' > /etc/crontabs/root

CMD ["crond", "-f", "-d", "6"]
