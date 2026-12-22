# CONTABILIDAD CASA — INFORME TÉCNICO Y GUÍA DE CONTINUIDAD PARA OTRA IA

**Auditoría del repositorio:** 22 de diciembre de 2026.  
**Objetivo:** permitir que otra IA, Codex o un desarrollador comprenda el programa, identifique la versión correcta, continúe el trabajo sin confundir ramas y preserve los datos reales del usuario.  
**Alcance de la comprobación:** lectura de código fuente, ramas, etiquetas, Releases, instalador Inno Setup y flujo GitHub Actions. No se ha accedido al Windows del usuario ni a sus contabilidades personales para esta auditoría.

> **Regla fundamental:** no empezar editando \`main\` como si fuera la última versión. La última entrega encontrada es **V0.3.14**, cuyo código está en \`version/v0.3.14-windows\`; \`main\` sigue conteniendo V0.3.13. No considerar una compilación CI satisfactoria como prueba real de funcionamiento en el Windows del usuario.

## 1. Identificación y referencias verificadas

- **Nombre:** Contabilidad Casa. Aplicación independiente para Windows de gestión económica doméstica, con interfaz web local dentro de una ventana nativa.
- **Repositorio:** https://github.com/cronos880-lang/Contabilidad_Casa
- **Rama predeterminada:** [\`main\`](https://github.com/cronos880-lang/Contabilidad_Casa/tree/main), código **V0.3.13**. Último commit observado: \`783c3b203e4367b9aa1797d6b3e4ba097d82e12f\`.
- **Rama de la última entrega:** [\`version/v0.3.14-windows\`](https://github.com/cronos880-lang/Contabilidad_Casa/tree/version/v0.3.14-windows), código **V0.3.14**. Último commit observado: \`38cead8782a14ee9c97bc7c1c95e3551eaddfd0a\`.
- **Release V0.3.14:** https://github.com/cronos880-lang/Contabilidad_Casa/releases/tag/v0.3.14. Etiqueta \`v0.3.14\` apuntando al commit \`38cead8782a14ee9c97bc7c1c95e3551eaddfd0a\`.
- **Instalador completo:** \`Instalar_Contabilidad_Casa_V0.3.14.exe\`, **14.926.161 bytes**, SHA-256 \`708814b62be225fec0cc631cb18533c3a90bd59eadfdeed7ba638c587f9c121f\`, en Assets de la Release.
- **ZIP de instalación:** \`Contabilidad_Casa_V0.3.14_INSTALADOR_WINDOWS.zip\`, **14.424.800 bytes**, SHA-256 \`6c01ed4b9c661a520deaacbbf3357ad032f97b9f805e1f9f72c3fd2a087cb5b4\`, en la misma Release y en \`entregas/\` de la rama de entrega.
- **Histórico V0.3.9:** [\`historico/v0.3.9-fuentes\`](https://github.com/cronos880-lang/Contabilidad_Casa/tree/historico/v0.3.9-fuentes) y [Release \`V0.3.9-base\`](https://github.com/cronos880-lang/Contabilidad_Casa/releases/tag/V0.3.9-base); el instalador base \`Instalar_Contabilidad_Casa_V0.3.9.exe\` tiene SHA-256 \`c7b7aece9eb135e5c56cd9d0731c036e937f9f160425d4540edcc20fffb67aa0\`. La etiqueta histórica apunta a la rama fuente histórica, no a \`main\`.
- **Estado de aprobación y pruebas:** el usuario eligió V0.3.14 como la última versión que deseaba instalar. Existe EXE publicado y GitHub Actions exitoso. **No se ha verificado en esta auditoría que haya instalado y probado V0.3.14 en su Windows**, ni debe afirmarse sin confirmación posterior. No generar nuevas versiones, tags, ZIP o Releases por meros cambios de documentación o commits.

### Tabla de estados (no confundir)

| Estado | Valor comprobado |
|---|---|
| Código de \`main\` | V0.3.13 |
| Último código de entrega localizada | V0.3.14, rama \`version/v0.3.14-windows\` |
| Última Release de Windows localizada | \`v0.3.14\`, EXE completo disponible |
| Compilación automatizada Windows | **Correcta**, Actions run [44483442644](https://github.com/cronos880-lang/Contabilidad_Casa/actions/runs/44483442644), 19/11/2026 |
| Última instalación y pruebas *reales* del usuario en Windows | **No verificadas** por esta auditoría |
| Histórica de instalación base | V0.3.9, fuentes y EXE conservados |

**Advertencia de documentación:** los README presentes antes de este informe describían todavía V0.3.13 y algunas operaciones históricas como pendientes. Antes de asumir que una afirmación antigua sigue vigente, verificar los refs y Releases actuales.

## 2. Finalidad y funciones del programa

La aplicación permite crear y mantener **varias contabilidades independientes**, cada una con su Excel, historial y copias. No debe crear contabilidades de muestra ni perfiles predefinidos en una instalación nueva.

La interfaz permite:

1. Crear, seleccionar, renombrar y retirar contabilidades; elegir opcionalmente carpeta de almacenamiento.
2. **Gastos del mes**: consultar y editar importes por conceptos originales y categorías personalizadas, organizados en cinco grupos.
3. **Ingresos**: ingresos habituales con variaciones por mes y un ingreso extra.
4. **Cuentas bancarias**: saldos y variación mensual según el modelo Excel.
5. **Anotar compras**: movimientos con fecha, descripción, importe y categoría; alta, edición y eliminación, vinculados a los totales.
6. Crear categorías personalizadas, moverlas entre grupos y **eliminar incluso categorías originales**, con confirmación y copia de respaldo previa.
7. **Gráfica mensual** de anillo **por categoría individual**, incluidas categorías personalizadas, con selector de mes y año.
8. **Gráficas anuales**: evolución bancaria, comparación entre años y anillo de gastos por **cinco grupos**.
9. Exportar **copia completa ZIP**, importar una contabilidad desde ZIP y restaurar una copia de la contabilidad activa; abrir o descargar el Excel (el Excel aislado **no** equivale a copia completa).
10. Cerrar la ventana desde el encabezado; iniciarse maximizada, no en modo pantalla completa exclusivo.

Los cinco grupos establecidos en código son: **Recibos e impuestos** (filas 9–15), **Seguros y vivienda** (16–21), **Servicios y suscripciones** (22–29), **Gastos variables** (30–34) e **Hipoteca** (35).

## 3. Arquitectura y archivos

La fuente que debe leerse primero es la rama [\`version/v0.3.14-windows\`](https://github.com/cronos880-lang/Contabilidad_Casa/tree/version/v0.3.14-windows), no la raíz de \`main\` si se trata de la última entrega.

| Archivo | Responsabilidad |
|---|---|
| [\`Contabilidad_Casa.py\`](https://github.com/cronos880-lang/Contabilidad_Casa/blob/version/v0.3.14-windows/Contabilidad_Casa.py) | Servidor HTTP local, API, lectura/actualización conservadora de XLSX, JSON, validaciones, migraciones y cálculos mensuales/anuales. La constante \`VERSION\` vale \`V0.3.14\`. |
| [\`Contabilidad_Casa_Windows.py\`](https://github.com/cronos880-lang/Contabilidad_Casa/blob/version/v0.3.14-windows/Contabilidad_Casa_Windows.py) | Entrada Windows; inicia servidor en \`127.0.0.1\` con puerto libre, crea ventana de \`pywebview\`/EdgeChromium (WebView2), maximiza y cierra servidor al salir. |
| [\`perfiles.py\`](https://github.com/cronos880-lang/Contabilidad_Casa/blob/version/v0.3.14-windows/perfiles.py) | Índice y almacenamiento de perfiles, creación, renombrado, archivado, exportación/importación/restauración ZIP, comprobaciones de integridad, migración legado. |
| [\`web/index.html\`](https://github.com/cronos880-lang/Contabilidad_Casa/blob/version/v0.3.14-windows/web/index.html) | Pantalla de perfiles y estructura de la interfaz, seis pestañas, año/mes, barra superior. |
| [\`web/app.js\`](https://github.com/cronos880-lang/Contabilidad_Casa/blob/version/v0.3.14-windows/web/app.js) | Estado del cliente, formularios, peticiones locales, representación SVG y comportamiento interactivo de las gráficas. |
| [\`web/app.css\`](https://github.com/cronos880-lang/Contabilidad_Casa/blob/version/v0.3.14-windows/web/app.css) | Diseño visual, responsividad, tipografía, gráficos y estados interactivos. |
| \`Plantilla_Cuentas.xlsx\` | Plantilla genérica inicial para nuevos perfiles (sin movimientos personales). |
| \`Contabilidad_Casa.ico\` | Icono del programa y del instalador. |
| [\`Instalador_Contabilidad_Casa_V0.3.14.iss\`](https://github.com/cronos880-lang/Contabilidad_Casa/blob/version/v0.3.14-windows/Instalador_Contabilidad_Casa_V0.3.14.iss) | Script Inno Setup 6 para generar un instalador Windows completo. |
| [\`.github/workflows/instalador-v0314-windows.yml\`](https://github.com/cronos880-lang/Contabilidad_Casa/blob/version/v0.3.14-windows/.github/workflows/instalador-v0314-windows.yml) | Pipeline de compilación/verificación y publicación de entrega Windows. |
| [\`INSTALACION_WINDOWS_V0.3.14.md\`](https://github.com/cronos880-lang/Contabilidad_Casa/blob/version/v0.3.14-windows/INSTALACION_WINDOWS_V0.3.14.md) | Indicaciones de instalación completa y protección de datos. |

**Tecnología:** Python (servidor y lógica con librería estándar, usando \`decimal\`, \`http.server\`, \`zipfile\`, \`xml.etree\`, etc.); HTML/CSS/JavaScript nativos y **SVG** para las gráficas. No consta un framework frontend ni una base SQL. Para el EXE Windows se usaron **Python 3.12, PyInstaller 6.22.3, pywebview 6.2.1, WebView2 e Inno Setup 6**. El código de la web también se ejecuta en navegador local sin \`pywebview\`. Confirmar versión exacta de cada herramienta si se cambia la compilación.

**FigCraft/ArtCraft:** se utilizó como **referencia de diseño** para afinar V0.3.14; **no** forma parte de las dependencias de ejecución de Contabilidad Casa. No sustituir el renderizador SVG por FigCraft, Rust, Godot u otro motor sin aprobación.

## 4. Persistencia: MUY IMPORTANTE

La aplicación **no guarda los datos reales dentro del EXE ni de la carpeta de instalación**. Hay dos niveles:

**Índice de perfiles:** \`%LOCALAPPDATA%\ContabilidadCasaV031\perfiles.json\` (por defecto en Windows). Cada entrada guarda \`id\`, \`name\`, \`location\`; existe \`active\` y un indicador \`migrated\`. La clase \`Profiles\` lee también las variables de entorno \`CC_CONFIG_DIR\` y \`CC_DATA_DIR\` para ubicaciones alternativas.

**Directorio predeterminado de contabilidades:** \`%USERPROFILE%\Documents\Contabilidad Casa\Contabilidades\`, o la ubicación elegida por el usuario. Cada perfil vive en una carpeta independiente con sufijo identificativo y contiene:

- \`Cuentas.xlsx\`: Excel personal con cifras, saldos y fórmulas.
- \`Gastos_detallados.json\`: movimientos, bases, categorías e ingresos mensuales.
- \`Copias_seguridad/\`: respaldos y versiones anteriores.

En la V0.3.14 el programa reconoce **2026 y 2027**; no presuponer soporte automático para 2028 y posteriores. Usa \`xl/worksheets/sheet1.xml\` para 2026, \`sheet2.xml\` para 2027 y \`sheet3.xml\` para bancos; los meses están en columnas **E–P** en hojas anuales. Las cuentas bancarias mensuales aparecen en el código solo para **2026**, con filas 7 y 8 de la hoja de bancos (columnas B–M). Ingresos habituales: filas 38 y 39; ingreso extra: fila 40.

### Modelo \`Gastos_detallados.json\`

El formato incluye \`version: 1\`, \`bases\`, \`items\`, \`categories\`, \`customBases\` y, cuando existen, \`monthlyIncomes\`, \`deletedBaseCategories\`, \`incomeSnapshotV036\`. No eliminar claves históricas ni introducir una migración irreversible sin respaldo y pruebas.

- \`bases\`: parte manual de conceptos vinculados al Excel; claves como \`YYYY-MM-fila\`.
- \`items\`: movimientos con \`id\`, \`year\`, \`month\`, \`row\`, \`amount\`, \`date\`, \`description\` y, según el caso, \`categoryId\`.
- \`categories\`: categorías personalizadas con \`id\`, \`name\`, \`row:0\` y \`group\`.
- \`customBases\`: importes manuales de categorías personalizadas, claves \`YYYY-MM-idCategoria\`.
- \`monthlyIncomes\`: objeto por \`YYYY-MM\` con posibles claves \`"38"\` y \`"39"\`.
- \`deletedBaseCategories\`: lista de números de fila de categorías originales ocultadas/eliminadas.

Los conceptos originales mantienen identificadores estables **\`base-9\` a \`base-35\`**, ligados a filas del XLSX. Una categoría personalizada tiene UUID y fila 0; **no** crear una fila extra en el Excel como sustituto de una categoría personalizada.

### Conservación de totales

Para una categoría original con compras detalladas, el importe del Excel es la **base manual + los movimientos**. Para una categoría personalizada, el total es \`customBase + movimientos\`, almacenado en el JSON y agregado al grupo para informes. **No sumar dos veces las compras.** En caso de divergencia entre XLSX y JSON, \`check_detail_consistency\` detiene la escritura. La función \`patch_cells\` preserva en lo posible el XML original y **no permite sobrescribir una celda con fórmula**.

## 5. Copias de seguridad y operaciones con riesgo

La acción «Guardar copia completa» genera un ZIP validable de **exactamente** \`manifest.json\`, \`Cuentas.xlsx\` y \`Gastos_detallados.json\`; \`manifest.json\` contiene \`format: ContabilidadCasaBackup\`, \`schema:1\`, nombre, fecha y hashes SHA-256. El código limita la copia a **35 MiB** y valida estructura, integridad y referencias. El botón «Descargar Excel» **no protege** las categorías personalizadas, compras y ajustes mensuales del JSON.

- **Importar** crea otro perfil; no debe sobrescribir uno existente.
- **Restaurar** crea primero un ZIP fechado \`Antes_de_restaurar_...\` y tiene intento de recuperación del estado anterior si falla la escritura.
- **Eliminar un perfil** archiva toda su carpeta y genera un ZIP en \`%LOCALAPPDATA%\ContabilidadCasaV031\Contabilidades_eliminadas\`; no equivale a una eliminación física inmediata.
- **Eliminar una categoría** exige confirmar su nombre y crea un ZIP completo previo en \`Copias_seguridad\`. En categorías originales limpia importes de los meses y marca la fila como eliminada en el JSON, conservando el nombre/fila del Excel para no romper fórmulas. Es una operación **destructiva para los importes y movimientos de esa categoría**, aunque recuperable desde ZIP.
- Las escrituras utilizan archivos temporales, validaciones, copia previa y/o recuperación; hay un \`WRITE_LOCK\` compartido para operaciones sobre el perfil activo.

**Antes de cambiar código de persistencia, categoría, importes, instalaciones o migraciones:** hacer una exportación ZIP **de cada perfil** y guardarla fuera del directorio de instalación. Probar importación y restauración en una carpeta separada. No subir datos económicos reales, archivos \`Cuentas.xlsx\` rellenados, \`Gastos_detallados.json\`, \`perfiles.json\`, directorios personales ni respaldos a repositorios o herramientas públicas.

## 6. API local y seguridad

El proceso Windows inicia un servidor \`ThreadingHTTPServer\` en **\`127.0.0.1\`**, puerto efímero. \`GET /\` sirve HTML e inyecta un token de sesión generado con \`secrets.token_urlsafe(32)\`. Las peticiones POST se autentican mediante la cabecera **\`X-CC-Token\`** (\`hmac.compare_digest\`). La aplicación añade cabeceras para evitar cacheado y MIME sniffing. Además se valida el perfil activo para no escribir sobre otro perfil.

**GET**: \`/\`, \`/index.html\`, \`/app.css\`, \`/app.js\`, \`/api/profiles\`, \`/api/info\`, \`/api/annual\`, \`/api/details\`, \`/api/download\`, \`/api/categories/impact\`.

**POST**: \`/api/save\`, \`/api/detail\`, \`/api/open\`, \`/api/exit\`, \`/api/profiles/select\`, \`/api/profiles/create\`, \`/api/profiles/rename\`, \`/api/profiles/delete\`, \`/api/profiles/folder\`, \`/api/backup\`, \`/api/backup/native\`, \`/api/backup/import\`, \`/api/backup/restore\`, \`/api/categories/create\`, \`/api/categories/move\`, \`/api/categories/delete\`.

El código impone límites de entrada (solicitudes JSON hasta 100.000 bytes; ZIP binarios hasta 35 MiB) y controles sobre importación y rutas. **Esto es una descripción del código, no una auditoría de seguridad completa.** No abrir el servidor hacia la red ni eliminar el token sin análisis.

## 7. Gráficas — estado V0.3.14

El renderizado utiliza **SVG generado dinámicamente en \`web/app.js\` y estilizado en \`web/app.css\`**. No añadir bibliotecas externas solo para dibujar gráficos.

- **Mensual:** anillo por **categorías individuales** con importes y porcentajes, categorías originales y personalizadas, selección año/mes; datos derivados de \`/api/info\` sin duplicar movimientos.
- **Anual:** anillo por **cinco grupos**, no por categorías; datos de \`/api/annual\`. Colores fijos por grupo.
- **Bancos:** evolución mensual y comparativa entre años con SVG, ejes, barras, valores y desplazamiento horizontal cuando procede.
- **Mejora visual V0.3.14:** paleta más coherente, nitidez, leyendas refinadas, sectores y leyenda con resaltado mutuo, interacción por puntero/teclado, formato adaptable a pantalla.

Si hay ajustes o devoluciones negativas, la representación sectorial no debe falsear las sumas: verificar expresamente el tratamiento de importes negativos, el total representado y el texto informativo. Probar categorías numerosas, importes pequeños, 0 €, meses vacíos, varias fechas y cambios de mes sin guardar.

FigCraft no es una dependencia de ejecución; su utilidad es **prototipado gráfico / referencia vectorial** cuando aporte valor, sin sustituir el motor aprobado.

## 8. Instalación Windows, ramas y compilación

La instalación base histórica fue **V0.3.9**, con Inno Setup. La entrega V0.3.14 es una **instalación completa**, no un parche. Su \`.iss\` conserva el **AppId** histórico \`{91D877A0-0DD7-431D-A420-74B111C944B4}\`, los accesos directos y la instalación por usuario bajo \`{localappdata}\Programs\Contabilidad Casa\`. **No** contiene rutinas para borrar la configuración ni los perfiles.

Para reinstalar: exportar primero todas las contabilidades, cerrar Contabilidad Casa y Excel, desinstalar desde Windows (sin borrar directorios de datos), instalar V0.3.14 y comprobar perfiles, cifras y restauración. Si una versión nueva falla, conservar instaladores/referencias anteriores y restaurar mediante copia ZIP completa; nunca reemplazar datos reales por la plantilla vacía.

**GitHub Actions V0.3.14:** archivo \`.github/workflows/instalador-v0314-windows.yml\` en \`version/v0.3.14-windows\`. Compila con \`windows-latest\`, Python 3.12, PyInstaller 6.22.3, pywebview 6.2.1 e Inno Setup 6. Ejecuta \`py_compile\` de los tres módulos Python y \`node --check web/app.js\`; rechaza modo de prueba y datos personales, comprueba los archivos compilados, crea EXE y ZIP, calcula SHA-256 y publica. La ejecución **44483442644** consta como \`success\`.

**Precaución importante:** ese workflow se dispara mediante **push a \`version/v0.3.14-windows\`** e intenta volver a publicar el instalador y una Release. La Release \`v0.3.14\` ya existe y el workflow está diseñado para no sobrescribir una Release existente. **No hacer commits triviales en esa rama ni relanzar el pipeline sin revisar su comportamiento**, pues podría provocar un fallo de publicación o trabajo redundante. Para documentación general es preferible \`main\`.

Las dependencias de escritorio **no** se necesitan para el servidor web local. Se debe consultar antes de integrar librerías, motores, configuraciones sensibles o herramientas de pago.

## 9. Pruebas: evidencias, límites y regresiones recomendadas

**Evidencia remota verificada:** la Release \`v0.3.14\` existe con sus dos paquetes; el workflow GitHub Actions terminó en \`success\` y sus pasos declaran comprobaciones de sintaxis, empaquetado y presencia de recursos. **No equivale a una prueba real interactiva con datos del usuario en Windows.** No se observó en la rama revisada una suite independiente de pruebas automatizadas completa.

Para aceptar una próxima modificación, ejecutar al menos:

1. Inicio sin perfiles y creación de perfil vacío; selección, renombrado, retorno y cierre.
2. Aislamiento de **dos** perfiles: cambios en uno no afectan al otro.
3. Lectura/guardado de importes, ingresos habituales y extras, y bancos; comparar con Excel.
4. Crear, mover y eliminar categoría con y sin movimientos; comprobar ZIP anterior, totales y fórmulas.
5. Añadir, editar, borrar compras; sumas sin doble contabilización y consistencia Excel–JSON.
6. Probar **2026 y 2027**, meses sin datos, períodos pendientes y limitación de bancos de 2027.
7. Gráfica mensual por categoría y anual por grupos: totales, leyendas, colores estables, categorías personalizadas y ajustes negativos.
8. Exportar copia completa, importarla como nuevo perfil y restaurar sin perder datos ajenos.
9. Compilar y ejecutar EXE desde instalación limpia de Windows; confirmar accesos directos, WebView2, cierre y persistencia después de reinstalar.
10. Pruebas de regresión contra una copia anonimizada de datos reales; **nunca** ejecutar pruebas destructivas sobre los ficheros originales.

## 10. Limitaciones y asuntos que otra IA debe comprobar

- **\`main\` no coincide con la última Release**: resolver conscientemente la estrategia de ramas antes de programar. No efectuar merge automático sin examinar diferencias y ejecutar regresiones.
- **Años codificados 2026/2027**, con bancos disponibles solamente para 2026. Ampliar años implica revisar plantilla, rutas XML, cálculos, validaciones y interfaz; no basta con agregar un año al selector.
- La compatibilidad con categorías borradas y migraciones antiguas depende de \`deletedBaseCategories\`, \`bases\`, \`items\`, \`customBases\` y \`monthlyIncomes\`; cambiar su semántica puede descuadrar importes.
- El README de \`main\` contiene contexto histórico anterior a V0.3.14; verificar fuentes y tags actuales.
- No hay constancia verificada aquí de instalación V0.3.14 probada por el usuario en su Windows, ni de análisis antivirus/firma digital del nuevo EXE.
- Los datos reales no forman parte del repositorio. La validez de una entrega de código no demuestra recuperación correcta de un archivo personal concreto.
- GitHub Actions reacciona a cambios en la rama de entrega y podría intentar otra publicación; evitar pushes innecesarios a esa rama.

## 11. Instrucciones de trabajo para la IA que continúe el proyecto

1. **Leer este informe y el código real**, no confiar únicamente en versiones narradas en chats. Revisar \`AGENTS.md\` si aparece en la rama o entorno de trabajo.
2. Comprobar \`git status\`, ramas, commits, Releases y la versión local del usuario. Identificar con precisión **última desarrollada, publicada, probada y aprobada**.
3. Trabajar en el repositorio de **Contabilidad Casa**, no en Suite CAD, Suite de Programas B ni otras aplicaciones. No integrar por iniciativa propia.
4. Conservar diseño, cálculos, datos y funcionalidades aprobados; cambios localizados y reversibles. No modificar ficheros económicos originales para experimentar.
5. Usar copias ZIP completas antes de migrar, borrar, reinstalar o cambiar modelos de datos; verificar recuperación sobre datos de prueba.
6. Evaluar FigCraft/ArtCraft, Rust, Godot y REA solo cuando aporten valor y se confirme el acceso efectivo; no asumir que están conectados, ni instalar dependencias nuevas sin autorización.
7. Para desarrollo autorizado, investigar, implementar y probar con autonomía; distinguir claramente pruebas automáticas de pruebas reales Windows.
8. Documentar archivos modificados, dependencias/versiones, pruebas, limitaciones, compatibilidad y recuperación.
9. No declarar oficial una versión únicamente por haber compilado, hecho commit o publicado Release. **La aprobación oficial corresponde al usuario.**
10. No crear un ZIP/tag/Release por cada commit; solo cuando se solicite una entrega. Publicar los cambios permitidos en la rama correspondiente sin reescribir historial ni tocar datos privados.
11. **Nunca** presentar un enlace de descarga no verificado ni asumir que el ejecutable está instalado por el hecho de estar publicado.
12. Si la próxima tarea es una consulta, **no modificar código**; si es un encargo de desarrollo, probar y documentar antes de entregar.

---

### Fuentes primarias de esta auditoría

- [Código fuente V0.3.14](https://github.com/cronos880-lang/Contabilidad_Casa/tree/version/v0.3.14-windows).
- [\`Contabilidad_Casa.py\` — cálculos y API](https://github.com/cronos880-lang/Contabilidad_Casa/blob/version/v0.3.14-windows/Contabilidad_Casa.py).
- [\`perfiles.py\` — perfiles, datos y ZIP](https://github.com/cronos880-lang/Contabilidad_Casa/blob/version/v0.3.14-windows/perfiles.py).
- [\`web/app.js\` — gráfica mensual y anual](https://github.com/cronos880-lang/Contabilidad_Casa/blob/version/v0.3.14-windows/web/app.js).
- [Workflow Windows](https://github.com/cronos880-lang/Contabilidad_Casa/blob/version/v0.3.14-windows/.github/workflows/instalador-v0314-windows.yml) y [ejecución satisfactoria](https://github.com/cronos880-lang/Contabilidad_Casa/actions/runs/44483442644).
- [Release V0.3.14](https://github.com/cronos880-lang/Contabilidad_Casa/releases/tag/v0.3.14).
- [Código fuente histórico V0.3.9](https://github.com/cronos880-lang/Contabilidad_Casa/tree/historico/v0.3.9-fuentes) y [Release base V0.3.9](https://github.com/cronos880-lang/Contabilidad_Casa/releases/tag/V0.3.9-base).

**Fin del informe.**
