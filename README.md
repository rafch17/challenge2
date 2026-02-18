

# 🚀 Challenge 2 – CRUD Vue + Flask + Redis (Docker + Azure)

Este proyecto implementa un **CRUD de tareas** usando:

* **Frontend:** Vue 3 + Vuetify + Axios
* **Backend:** Flask + Redis
* **Infraestructura:** Docker + Azure Container Apps + Azure Container Registry

👉 **Frontend en producción:**
🔗 [https://challenge2-frontend.blueriver-68a872dc.eastus.azurecontainerapps.io/](https://challenge2-frontend.blueriver-68a872dc.eastus.azurecontainerapps.io/)

---

## 🧩 Arquitectura

```
[ Vue + Vuetify ]
        |
        | HTTP (Axios)
        v
[ Flask API ] ─── Redis (mismo contenedor)
        |
     Docker
        |
Azure Container Apps
```

* El **backend** corre Flask y Redis en **un solo contenedor**
* El **frontend** se sirve como archivos estáticos usando **Nginx**
* Ambos servicios están publicados en **Azure Container Apps**
* Las imágenes están almacenadas en **Azure Container Registry (ACR)**

---

## 📦 Backend – Flask + Redis

### Variables de entorno

El backend soporta estas variables:

```env
PORT=3001
REDIS_HOST=localhost
REDIS_PORT=6379
```

> Redis corre dentro del mismo contenedor, no se requiere servicio externo.

---

### 🐳 Dockerfile – Backend

```dockerfile
FROM python:3.11-slim

RUN apt-get update && \
    apt-get install -y redis-server && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

ENV PYTHONUNBUFFERED=1
ENV REDIS_PORT=6379

EXPOSE 3001

CMD redis-server --daemonize yes && python app.py
```

---

### 🔗 Endpoints del backend

| Método | Endpoint      | Descripción         |
| ------ | ------------- | ------------------- |
| GET    | `/health`     | Healthcheck + Redis |
| GET    | `/tasks`      | Obtener tareas      |
| POST   | `/tasks`      | Crear tarea         |
| PUT    | `/tasks/{id}` | Actualizar tarea    |
| DELETE | `/tasks/{id}` | Eliminar tarea      |

---

## 🎨 Frontend – Vue 3 + Vuetify

### Configuración del endpoint

En el frontend el backend ya está apuntado a Azure:

```js
API: "https://challenge2-backend.blueriver-68a872dc.eastus.azurecontainerapps.io/tasks"
```

---

### 🐳 Dockerfile – Frontend (Vue + Nginx)

```dockerfile
# ---------- BUILD ----------
FROM node:18-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

# ---------- NGINX ----------
FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

---

### 📄 nginx.conf

```nginx
server {
    listen 80;
    server_name _;

    root /usr/share/nginx/html;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

> Esto es clave para que Vue funcione correctamente como SPA.

---

## ☁️ Deploy en Azure

### 1️⃣ Login y ACR

```bash
az login
az acr login --name challenge2acr
```

---

### 2️⃣ Build & Push imágenes

```bash
docker build -t challenge2acr.azurecr.io/challenge2-backend:latest .
docker push challenge2acr.azurecr.io/challenge2-backend:latest
```

```bash
docker build -t challenge2acr.azurecr.io/challenge2-frontend:latest .
docker push challenge2acr.azurecr.io/challenge2-frontend:latest
```

---

### 3️⃣ Deploy Backend (Azure Container Apps)

```bash
az containerapp create \
  --name challenge2-backend \
  --resource-group rg-node-mongo-aks \
  --environment crud-env \
  --image challenge2acr.azurecr.io/challenge2-backend:latest \
  --target-port 3001 \
  --ingress external \
  --registry-server challenge2acr.azurecr.io
```

---

### 4️⃣ Deploy Frontend

```bash
az containerapp create \
  --name challenge2-frontend \
  --resource-group rg-node-mongo-aks \
  --environment crud-env \
  --image challenge2acr.azurecr.io/challenge2-frontend:latest \
  --target-port 80 \
  --ingress external \
  --registry-server challenge2acr.azurecr.io
```

---

## ✅ Resultado final

* ✔ CRUD completamente funcional
* ✔ Backend y frontend dockerizados
* ✔ Redis integrado
* ✔ CORS resuelto
* ✔ Deploy exitoso en Azure

🔗 **App en producción:**
[https://challenge2-frontend.blueriver-68a872dc.eastus.azurecontainerapps.io/](https://challenge2-frontend.blueriver-68a872dc.eastus.azurecontainerapps.io/)

---

## 🧠 Notas finales

* Redis dentro del mismo contenedor **NO es best practice** para producción real, pero **es válido para el challenge**
* Azure Container Apps maneja el networking automáticamente
* Vue genera `index.html` en build, **no se escribe a mano**

