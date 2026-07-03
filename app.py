from flask import Flask, render_template, jsonify
import random

app = Flask(__name__)

PROFILES = {
    "Gerencia": {
        "icon": "👔",
        "color": "#2563eb",
        "title": "Vista Gerencial de Downtime",
        "summary": "Consolida el downtime total, impacto económico, plantas críticas, riesgo operativo y avance del plan de recuperación.",
        "focus": "Tomar decisiones rápidas para reducir paradas no planificadas y proteger rentabilidad y servicio."
    },
    "Finanzas": {
        "icon": "💰",
        "color": "#16a34a",
        "title": "Vista Financiera de Downtime",
        "summary": "Cuantifica el costo del downtime por planta, línea, turno, orden y causa raíz.",
        "focus": "Medir pérdida económica, priorizar inversiones y justificar iniciativas con ROI."
    },
    "Ventas": {
        "icon": "🛒",
        "color": "#7c3aed",
        "title": "Vista Comercial",
        "summary": "Relaciona el downtime con el OTIF, atrasos de producción, pedidos en riesgo y cuentas críticas.",
        "focus": "Proteger promesas de entrega y evitar impacto en clientes estratégicos."
    },
    "Producción": {
        "icon": "🏭",
        "color": "#ea580c",
        "title": "Vista Operacional de Downtime",
        "summary": "Permite ver dónde se detiene la operación, por qué ocurre y qué acción inmediata debe tomar el supervisor.",
        "focus": "Recuperar producción en el turno, eliminar cuellos de botella y reducir paradas repetitivas."
    },
    "Plantas": {
        "icon": "🏢",
        "color": "#0891b2",
        "title": "Vista Multiplanta",
        "summary": "Compara downtime entre plantas, líneas y activos críticos con tendencia y benchmark interno.",
        "focus": "Replicar mejores prácticas y atacar la planta con mayor impacto."
    }
}

QUESTIONS = {
    "Gerencia": [
        {"q":"¿Cuántas horas de downtime llevamos este mes?","kpi":"14.6 h","a":"El downtime mensual acumulado está por encima del objetivo operativo. La mayor desviación proviene de Línea 3 y Planta Centro.","action":"Activar comité de recuperación y seguimiento diario de la línea crítica.","source":"SAP ERP + SAP MII"},
        {"q":"¿Dónde estamos perdiendo más dinero por paradas?","kpi":"USD 214k","a":"La pérdida económica se concentra en paradas no planificadas por mantenimiento correctivo y fallas repetitivas.","action":"Priorizar causas de alto impacto económico y plan de contención en 48 horas.","source":"SAP ERP"},
        {"q":"¿Qué planta requiere intervención inmediata?","kpi":"Planta Centro","a":"Planta Centro presenta la mayor combinación de downtime, órdenes atrasadas y riesgo de incumplimiento.","action":"Escalar plan intensivo de recuperación con operaciones y mantenimiento.","source":"SAP ERP + SAP ME"}
    ],
    "Finanzas": [
        {"q":"¿Cuál es el costo semanal del downtime?","kpi":"USD 52k/semana","a":"El costo semanal se distribuye entre pérdida de producción, sobretiempo, reproceso y penalización por atrasos.","action":"Monitorear costo real por causa y priorizar iniciativas con payback corto.","source":"SAP ERP"},
        {"q":"¿Qué causa genera mayor impacto financiero?","kpi":"Falla mecánica recurrente","a":"La mayor pérdida proviene de una falla mecánica recurrente en equipo crítico que genera paradas prolongadas.","action":"Justificar inversión en mantenimiento predictivo y repuestos críticos.","source":"SAP ERP + SAP MII"},
        {"q":"¿Qué ahorro potencial tendríamos al bajar el downtime?","kpi":"USD 86k/mes","a":"Reducir 3.2 horas de downtime mensual permitiría recuperar cerca de USD 86k al mes.","action":"Aprobar iniciativas de automatización y mantenimiento planificado.","source":"SAP ERP + SAP CAP"}
    ],
    "Ventas": [
        {"q":"¿Cómo afecta el downtime al OTIF?","kpi":"OTIF 92.1%","a":"Las paradas no planificadas impactan la capacidad disponible y reducen el cumplimiento OTIF en pedidos urgentes.","action":"Repriorizar pedidos críticos y ajustar promesa comercial temporalmente.","source":"SAP ERP + SAP BTP"},
        {"q":"¿Qué pedidos están en riesgo?","kpi":"12 pedidos","a":"Existen 12 pedidos con riesgo alto por atrasos asociados al downtime de la línea crítica.","action":"Coordinar plan de recuperación y comunicación proactiva con clientes clave.","source":"SAP ERP + SAP CAP"},
        {"q":"¿Qué clientes podrían verse afectados?","kpi":"4 cuentas estratégicas","a":"Cuatro cuentas estratégicas dependen de productos fabricados en la línea con mayor downtime.","action":"Proteger asignación de capacidad y seguimiento comercial diario.","source":"SAP ERP"}
    ],
    "Producción": [
        {"q":"¿Qué línea tiene más downtime?","kpi":"Línea 3 = 6.2 h","a":"Línea 3 es la más afectada por paradas frecuentes asociadas a falla mecánica y tiempos altos de set-up.","action":"Atacar causas de mayor frecuencia y revisar estándar de arranque y cambio.","source":"SAP MII"},
        {"q":"¿Cuál es la principal causa?","kpi":"Mantenimiento correctivo","a":"El mantenimiento correctivo explica la mayor proporción del downtime total del periodo.","action":"Aumentar control preventivo y monitoreo de activos críticos.","source":"SAP ME + SAP MII"},
        {"q":"¿Qué orden está más afectada?","kpi":"OP-48217","a":"La orden OP-48217 presenta el mayor atraso por detenciones acumuladas y pérdida de rendimiento.","action":"Reprogramar secuencia, priorizar recursos y evaluar línea alterna.","source":"SAP ME"}
    ],
    "Plantas": [
        {"q":"¿Cuál es el ranking de plantas por downtime?","kpi":"Norte 5.1h · Centro 14.6h · Sur 8.3h","a":"Planta Norte tiene el mejor control; Planta Centro concentra el mayor impacto operativo y económico.","action":"Replicar mejores prácticas de Norte y reforzar plan de recuperación en Centro.","source":"SAP ERP + SAP MII"},
        {"q":"¿Dónde existen más microparadas?","kpi":"Planta Sur","a":"Planta Sur presenta mayor cantidad de microparadas por variabilidad del proceso y ajustes frecuentes.","action":"Implementar análisis de microparadas y mejora de estabilidad operacional.","source":"SAP ME"},
        {"q":"¿Qué planta muestra mejor tendencia?","kpi":"Planta Norte -1.8h","a":"Planta Norte ha reducido consistentemente el downtime gracias a disciplina operacional y mantenimiento preventivo.","action":"Estandarizar su modelo y extenderlo al resto de plantas.","source":"SAP BTP + SAP CAP"}
    ]
}

def live_metrics():
    return {
        "downtime": round(random.uniform(12.8, 16.9), 1),
        "target": 10.0,
        "cost_month": round(random.uniform(186, 235), 1),
        "cost_week": round(random.uniform(44, 60), 1),
        "microstops": round(random.uniform(2.8, 5.7), 1),
        "availability": round(random.uniform(72.0, 86.5), 1),
        "otif": round(random.uniform(90.2, 95.1), 1),
        "orders_risk": random.randint(8, 16),
        "clients_risk": random.randint(2, 7),
        "line_critical": random.choice(["Línea 3", "Línea 2", "Línea 5"]),
        "cause_top": random.choice(["Falla mecánica", "Set-up", "Falla eléctrica", "Falta de material", "Ajuste proceso"]),
        "plant_critical": random.choice(["Planta Centro", "Planta Sur", "Planta Norte"]),
        "savings": round(random.uniform(74, 98), 1),
        "margin_impact": round(random.uniform(1.4, 3.1), 1),
        "quality": round(random.uniform(93.0, 98.4), 1),
        "mii_events": random.randint(22, 48),
        "me_orders": random.randint(9, 24),
        "cap_apps": random.randint(5, 12),
        "btp_flows": random.randint(4, 9),
        "erp_cases": random.randint(10, 19),
        "sales_month": round(random.uniform(5.1, 8.3), 2),
        "plant_score": round(random.uniform(70.1, 89.4), 1),
        "recovery_rate": round(random.uniform(78.0, 93.0), 1),
        "backlog": random.randint(11, 31)
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/kpis')
def kpis():
    return jsonify(live_metrics())

@app.route('/api/profile/<name>')
def profile(name):
    info = PROFILES.get(name, PROFILES['Gerencia'])
    qs = QUESTIONS.get(name, [])
    return jsonify({"info": info, "questions": qs})

@app.route('/api/sim/<sap>')
def sim(sap):
    sap = sap.upper()
    data = {
        "ERP": {
            "title": "SAP ERP",
            "message": "Simula el costo del downtime, impacto en pedidos, backlog y margen por línea y planta.",
            "endpoint": "/sap/erp/downtime/costing-overview",
            "payload": {"downtime_usd": f"USD {round(random.uniform(186,235),1)}k", "pedidos_riesgo": random.randint(8,16), "backlog": random.randint(11,31)}
        },
        "MII": {
            "title": "SAP MII",
            "message": "Simula eventos de parada, microparadas, causa raíz y análisis en tiempo real por activo.",
            "endpoint": "/XMII/Illuminator?QueryTemplate=DOWN/Live/Analysis",
            "payload": {"linea": random.choice(["Línea 3","Línea 2"]), "downtime": f"{round(random.uniform(4.8,7.1),1)} h", "eventos": random.randint(22,48)}
        },
        "ME": {
            "title": "SAP ME",
            "message": "Simula órdenes afectadas, estado de ejecución, trazabilidad y recuperación del plan.",
            "endpoint": "/me/api/downtime/orders/status",
            "payload": {"orden": "OP-48217", "estado": "Atrasada", "recuperacion": f"{round(random.uniform(78,93),1)}%"}
        },
        "CAP": {
            "title": "SAP CAP",
            "message": "Simula microservicios de reglas para recomendar acciones sobre causas de downtime y priorización automática.",
            "endpoint": "/cap/odata/v4/DowntimeService",
            "payload": {"service": "DowntimeService", "rule": "Priorizar causa de mayor impacto económico + mayor frecuencia + equipo crítico"}
        },
        "BTP": {
            "title": "SAP BTP",
            "message": "Simula workflows, alertas ejecutivas y tableros colaborativos para recuperar disponibilidad.",
            "endpoint": "/btp/workflow/downtime-recovery-plan",
            "payload": {"workflow": "Plan recuperación downtime", "owner": "Gerente de Planta", "sla": "24h"}
        }
    }
    return jsonify(data.get(sap, data['ERP']))

@app.route('/api/actions')
def actions():
    return jsonify([
        {"prio":"Alta","area":"Producción","text":"Intervenir Línea 3 y reducir paradas no planificadas en el turno actual.","owner":"Jefe de Producción","color":"#ea580c"},
        {"prio":"Alta","area":"Mantenimiento","text":"Atacar falla mecánica recurrente en activo crítico y asegurar repuesto disponible.","owner":"Jefe de Mantenimiento","color":"#ef4444"},
        {"prio":"Alta","area":"Gerencia","text":"Revisar pérdida económica del mes y activar plan de recuperación en Planta Centro.","owner":"Gerente Industrial","color":"#2563eb"},
        {"prio":"Media","area":"Finanzas","text":"Cuantificar ahorro potencial de las iniciativas de reducción de downtime.","owner":"Controller","color":"#16a34a"},
        {"prio":"Media","area":"Ventas","text":"Replanificar compromisos comerciales de pedidos en riesgo y clientes estratégicos.","owner":"Gerente Comercial","color":"#7c3aed"},
        {"prio":"Media","area":"Plantas","text":"Replicar mejores prácticas de Planta Norte en Planta Centro y Sur.","owner":"Gerente de Plantas","color":"#0891b2"}
    ])

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
