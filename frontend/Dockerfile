FROM node:22-alpine

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

EXPOSE 80

CMD ["sh", "-c", "npm run build && npm run preview -- --host 0.0.0.0 --port 80 --strictPort"]
