# Historias de usuario

## HU-01 - Inicio de sesion

Como administrador, quiero entrar al sistema para administrar los autobuses.

Aceptacion:
- Entrar con los datos correctos.
- Mostrar la lista de autobuses despues de iniciar sesion.

Rechazo:
- No permitir datos incorrectos.
- No permitir los campos vacios.

## HU-02 - Registrar autobuses

Como administrador, quiero registrar autobuses para tener sus datos guardados.

Aceptacion:
- Guardar la placa, marca y capacidad.
- Mostrar un mensaje cuando se registre.

Rechazo:
- No aceptar placas repetidas.
- No aceptar campos vacios.
- La capacidad debe estar entre 1 y 100.

## HU-03 - Consultar autobuses

Como administrador, quiero ver los autobuses registrados.

Aceptacion:
- Mostrar los registros guardados.
- Buscar por placa o marca.

Rechazo:
- Mostrar un mensaje cuando no existan registros.
- Avisar cuando una busqueda no encuentre resultados.

## HU-04 - Editar autobuses

Como administrador, quiero cambiar los datos de un autobus.

Aceptacion:
- Permitir modificar sus datos.
- Mostrar un mensaje al guardar los cambios.

Rechazo:
- No aceptar placas repetidas.
- No aceptar campos vacios.
- No aceptar capacidades fuera del rango.

## HU-05 - Eliminar autobuses

Como administrador, quiero eliminar autobuses que ya no se utilicen.

Aceptacion:
- Eliminar el autobus despues de confirmar.
- Actualizar la lista.

Rechazo:
- Mantener el registro si se cancela.
- No permitir eliminar un registro inexistente.
