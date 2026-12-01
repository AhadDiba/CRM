# مرحله ساخت Frontend؛ خروجی داخل Image نهایی Caddy قرار می‌گیرد
FROM node:22-alpine AS build
WORKDIR /app
COPY package.json package-lock.json* ./
RUN if [ -f package-lock.json ]; then npm ci; else npm install; fi
COPY . .
RUN test -f "src/assets/fonts/Vazirmatn[wght].woff2" || (echo "فایل فونت Vazirmatn در src/assets/fonts نیست." && exit 1)
RUN npm run build

FROM caddy:2-alpine
COPY --from=build /app/dist /srv
# Caddyfile از deploy/Caddyfile به‌صورت Volume فقط‌خواندنی متصل می‌شود
