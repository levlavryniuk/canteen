FROM oven/bun:1-alpine
WORKDIR /srv
COPY src ./src
USER bun
ENV PORT=8080
EXPOSE 8080
CMD ["bun", "src/main.ts"]
