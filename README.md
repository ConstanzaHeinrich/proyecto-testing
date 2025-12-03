# 🧪 Chat en tiempo real con sockets + Testing (TDD & pytest)

Proyecto en Python que implementa un **chat en tiempo real por consola** usando **sockets TCP** y **múltiples clientes concurrentes**, junto con una batería de **pruebas unitarias e integración** escritas con `pytest`, aplicando el ciclo **TDD: Red → Green → Refactor**.

---

## 🚀 Descripción general

Este proyecto simula un pequeño sistema de chat donde:

- Un **servidor** acepta múltiples conexiones de clientes.
- Cada **cliente** puede enviar mensajes que se difunden al resto de usuarios conectados.
- El servidor maneja **desconexiones inesperadas** sin caerse.
- Se valida el contenido de los mensajes antes de procesarlos.

El foco no es solo que el chat “funcione”, sino que esté cubierto por pruebas automatizadas que validan la lógica crítica y el comportamiento del sistema bajo distintos escenarios.

---

## 🧠 Objetivos del proyecto

- Practicar **programación de red** con `socket` y `threading`.
- Diseñar un servidor capaz de manejar **varios clientes en paralelo**.
- Aplicar **buenas prácticas de testing** en Python con `pytest`.
- Usar **TDD (Test-Driven Development)** para una funcionalidad crítica (`broadcast`).
- Simular casos reales: desconexiones inesperadas, clientes defectuosos, mensajes inválidos, etc.

---

## 🧩 Componentes principales

### 🖥️ Servidor (`server2.py`)

- Abre un socket en `HOST` y `PORT`.
- Acepta conexiones entrantes y las guarda en una lista compartida `clients`.
- Lanza un hilo por cliente para escuchar sus mensajes.
- Usa un `lock` para proteger el acceso concurrente a la lista de clientes.
- Implementa:
  - `broadcast(...)`: envía un mensaje a todos los clientes **menos al emisor** y elimina de la lista a los que fallen.
  - `validar_mensaje(...)`: valida que el mensaje no esté vacío, no sean solo espacios y no supere un límite de longitud.

### 💬 Cliente (`cliente2.py`)

- Se conecta al servidor mediante socket TCP.
- Usa dos hilos:
  - Uno para **recibir mensajes** del servidor.
  - Otro para **enviar mensajes** que el usuario escribe en consola.
- Maneja errores de conexión/envío y cierra el socket de forma ordenada.

---

## 🧪 Testing y TDD

El proyecto incluye una suite de pruebas con `pytest` que cubre:

### ✅ Pruebas unitarias

Ubicadas en `tests/unit/`:

- `test_broadcast.py`  
  - Verifica que:
    - `broadcast` envía el mensaje a todos los clientes menos al emisor.
    - Si un cliente falla al recibir (`send` lanza excepción), se elimina de la lista de clientes.
  - Esta funcionalidad se desarrolló con **TDD**:
    - Primero se escribieron los tests (**Red**).
    - Luego se implementó/ajustó `broadcast` hasta que pasaron (**Green**).
    - Después se refactorizó la función usando `lock` y `clients.copy()` de forma segura (**Refactor**).

- `test_validacion_mensajes.py`  
  - Prueba la función `validar_mensaje` con:
    - Mensaje válido simple.
    - Mensaje vacío.
    - Mensaje con solo espacios.
    - Mensajes demasiado largos.
    - Mensajes en el límite (200 caracteres).
  - Cubre **casos positivos y negativos** de validación de entrada.

### 🌐 Pruebas de integración

Ubicadas en `tests/test_integracion.py`:

- `test_conexion_basica`  
  - Arranca el servidor real.
  - Crea un cliente que se conecta y verifica la conexión/mensaje de bienvenida.

- `test_broadcast_entre_clientes`  
  - Conecta dos clientes al servidor.
  - Un cliente envía un mensaje.
  - El otro cliente lo recibe.
  - Valida la integración completa entre servidor, lista de clientes, hilos y sockets.

- `test_desconexion_inesperada`  
  - Simula que un cliente se desconecta de forma repentina.
  - Verifica que el servidor no se bloquea ni se cae.
  - Confirma que otro cliente puede seguir enviando mensajes sin verse afectado.

### 🧷 Fixtures y configuración (`conftest.py`)

En `tests/conftest.py` se definen **fixtures reutilizables**:

- Ajuste de `sys.path` para poder importar `server2.py`.
- `start_server`: levanta el servidor en un hilo de fondo para toda la sesión de tests.
- `cliente_conectado`: crea un socket de cliente ya conectado al servidor para usarlo en distintas pruebas de integración.

---

## 📁 Estructura del proyecto (simplificada)

```bash
.
├── testing/
│   ├── server2.py        # Servidor del chat (socket + threading + broadcast)
│   └── cliente2.py       # Cliente por consola
└── tests/
    ├── unit/
    │   ├── test_broadcast.py            # Tests unitarios de broadcast (TDD)
    │   └── test_validacion_mensajes.py  # Tests de validación de mensajes
    ├── test_integracion.py              # Tests de integración servidor + clientes
    └── conftest.py                      # Fixtures: start_server, cliente_conectado, etc.
