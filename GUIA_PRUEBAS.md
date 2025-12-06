# 📚 Guía de Prueba - Sistema de Gestión Educativa

## ✅ Verificación de la Integración Railway

### 1. **Conexión a la Base de Datos Railway**
La aplicación está configurada para conectarse a:
- **Host**: mainline.proxy.rlwy.net
- **Puerto**: 23015
- **Base de Datos**: railway
- **Usuario**: root
- **Contraseña**: YhQxpqkQyjnGzblzQYHbsLBGMyukJvTm

### 2. **Probar Crear un Curso**
1. Abre http://localhost:8080
2. Ve a la tarjeta "➕ Crear Curso (REST)"
3. Ingresa los datos:
   - Nombre: "Programación en Java"
   - Descripción: "Curso introductorio"
   - Fecha de Inicio: (selecciona una fecha)
   - Profesor: "Dr. Juan"
4. Haz clic en "✅ Crear Curso"
5. **Verifica en Railway**: Los datos deberían estar en la tabla `cursos`

### 3. **Probar Registrar un Alumno**
1. Ve a la tarjeta "👨‍🎓 Registrar Alumno (SOAP)"
2. Ingresa los datos:
   - Nombre: "Carlos Mendez"
   - Matrícula: "2024001"
   - Email: "carlos@universidad.edu"
   - Teléfono: "1234567890"
3. Haz clic en "✅ Registrar Alumno"

### 4. **Ver Lista de Cursos**
1. Ve a la tarjeta "📋 Lista de Cursos (REST)"
2. Haz clic en "🔄 Cargar Cursos"
3. Deberían aparecer todos los cursos creados

### 5. **Editar un Curso**
1. En la lista de cursos, haz clic en "Editar"
2. O ve a la tarjeta "✏️ Editar Curso (REST)"
3. Ingresa el ID del curso y el nuevo nombre
4. Haz clic en "✅ Actualizar"
5. **Verifica en Railway**: Los cambios deberían reflejarse en la BD

### 6. **Eliminar un Curso**
1. En la lista de cursos, haz clic en "Eliminar"
2. O ve a "✏️ Editar Curso" e ingresa el ID y haz clic en "🗑️ Eliminar"
3. **Verifica en Railway**: El registro debería estar eliminado

## 🗄️ Estructura de Tablas en Railway

### Tabla: `cursos`
```sql
CREATE TABLE cursos (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(255),
  descripcion VARCHAR(255),
  fecha_inicio DATE,
  profesor VARCHAR(255)
);
```

## 🔍 Consultas útiles para Railway

Para verificar los datos en Railway, puedes ejecutar:

```sql
-- Ver todos los cursos
SELECT * FROM cursos;

-- Ver cantidad de cursos
SELECT COUNT(*) FROM cursos;

-- Ver estructura de la tabla
DESCRIBE cursos;
```

## 🚀 URLs Importantes

- **Frontend**: http://localhost:8080
- **API REST Cursos**: http://localhost:8080/api/cursos
- **API REST por ID**: http://localhost:8080/api/cursos/{id}

## ⚠️ Notas Importantes

1. Los datos se guardan automáticamente en Railway (base de datos en la nube)
2. La tabla `cursos` se crea automáticamente al iniciar la aplicación
3. Hibernte usa `ddl-auto=update` para actualizar el esquema
4. Los cambios son inmediatos en Railway

## ✨ Funcionalidades Implementadas

✅ **REST (Cursos)**
- CREATE: POST /api/cursos
- READ: GET /api/cursos, GET /api/cursos/{id}
- UPDATE: PUT /api/cursos/{id}
- DELETE: DELETE /api/cursos/{id}

✅ **SOAP (Alumnos)**
- Endpoint disponible para integración con servicio SOAP
- Formulario listo para registrar y eliminar alumnos

## 📞 Soporte

Si hay problemas de conexión a Railway:
1. Verifica que tengas conexión a internet
2. Verifica las credenciales en application.properties
3. Revisa los logs de la aplicación en el terminal
