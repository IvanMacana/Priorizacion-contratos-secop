# Priorización de contratos de transporte en SECOP II
 
¿Qué contratos de mi entidad reviso primero este mes? Este proyecto analiza **11.457 contratos públicos** del sector transporte en Colombia y los ordena con un puntaje de 0 a 100, explicando en palabras el motivo de cada prioridad.
 
**Herramientas:** Python · HTML · Claude Code
 

**[Abrir el dashboard en el navegador](https://ivanmacana.github.io/Priorizacion-contratos-secop/)**

![Vista del dashboard](dashboard.png)
 
## El problema
 
Las entidades de transporte manejan muchos contratos de obra, interventoría y consultoría a la vez, con poca capacidad para hacerles seguimiento. Los datos están publicados en SECOP II, pero no indican qué es urgente, y muchos registros parecen desactualizados.
 
## Cómo funciona
 
1. **Datos (Python):** descarga desde la API de datos abiertos, limpieza y clasificación de los contratos.
2. **Puntaje de 0 a 100:** combina cercanía al vencimiento, tipo de contrato, prórrogas previas, suspensión y valor.
3. **Dashboard (HTML):** un solo archivo que funciona sin internet, con filtro para 56 entidades y cuatro gráficos que filtran la lista.

## Cómo ejecutarlo

Necesitas Python 3 y pandas.

```
pip install pandas
python scripts/1_descargar.py
python scripts/2_preparar.py
python scripts/3_dashboard.py
```

El resultado queda en `salida/dashboard.html`. Las cifras cambian según la fecha de descarga; las de este README tienen corte al 29 de diciembre de 2026.
 
## Hallazgos
 
Cifras del Instituto Nacional de Vías (INVÍAS), con corte al 29 de diciembre de 2026:
 
- **El 82 % de los contratos que figuran activos tiene la fecha de fin vencida** (1.958 de 2.385), y 1.652 llevan más de un año así.
- **El 39 % de los contratos vigentes vence en 7 días o menos** (166 de 427). Suman unos $2,2 billones de pesos colombianos.
- **Las interventorías tienen más prórrogas registradas que las obras:** 43,7 % frente a 29,5 %.
 
## Límites del análisis
 
- El puntaje es un criterio propio para ordenar la revisión. No es un modelo predictivo ni una probabilidad de prórroga.
- Una fecha vencida puede ser falta de actualización del registro, no un atraso real.
- El tipo de contrato ayuda a decidir dónde mirar primero, pero no prueba que cause la prórroga.
 
## Mi papel y el uso de IA
 
Definí el problema, las reglas de prioridad y los límites del análisis. El código se escribió con ayuda de Claude Code.
 
## Fuente de datos
 
[SECOP II - Contratos Electrónicos](https://www.datos.gov.co/Estad-sticas-Nacionales/SECOP-II-Contratos-Electr-nicos/jbjy-vk9h/about_data), datos abiertos de Colombia.
 
## Autor
 
**Iván Andrés Orozco Macana**, analista de datos · [LinkedIn](https://www.linkedin.com/in/iv%C3%A1n-andr%C3%A9s-orozco-macana-b96817233/) · [Portafolio](https://continuous-tuesday-56e.notion.site/Iv-n-Andr-s-Orozco-Macana-Portafolio-3faa19b74726801ba542dbcc9e8fff8b)
