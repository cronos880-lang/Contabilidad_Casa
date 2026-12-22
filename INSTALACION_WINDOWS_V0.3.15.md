# Entrega Windows V0.3.15

Parte de la V0.3.14, que sigue sin cambios en `version/v0.3.14-windows` y en su Release. `main` tampoco cambia.
**Versión oficial**, aprobada por el usuario el 22/12/2026 tras probarla en su Windows.

## Cambios

1. **Bancos y años:** saldos mensuales desde 2027 y años desde 2028. `Cuentas.xlsx` no tiene hojas para ellos: se guardan en la clave `nube` de `Gastos_detallados.json`, con el mismo formato que la versión web.
2. **Excel completo:** botón nuevo que crea y abre `Excel_completo.xlsx` en la carpeta de la contabilidad, con los totales de la aplicación. Sustituye a «Descargar Excel». «Abrir Excel» sigue abriendo `Cuentas.xlsx`.
3. **Comparación entre años:** los saldos iniciales se escriben en «Cuentas bancarias»; si faltan, se usa diciembre del año anterior.
4. **Nombres de las cuentas:** se toman de A7 y A8 de `Hoja2` del Excel.
5. **Copias automáticas:** de `Cuentas_antes_*` y `Gastos_detallados_antes_*` quedan las 30 últimas, una por día de los últimos 30 días con cambios y una por mes sin límite. Los ZIP y los demás archivos no se tocan.

## Instalar

Guarda una copia ZIP completa de cada contabilidad, cierra el programa y ejecuta el instalador. Mismo AppId: sustituye a la versión anterior sin desinstalar.

V0.3.14 puede abrir las contabilidades y ZIP de V0.3.15; conserva los datos nuevos, pero no los muestra.

## Pruebas

- `python pruebas/prueba_v0315.py`: datos inventados en una carpeta temporal.
- `pruebas/prueba_actualizacion_windows.ps1`: solo en GitHub Actions; instala V0.3.14, actualiza y abre el programa.
