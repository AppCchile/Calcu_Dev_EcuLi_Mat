import streamlit as st
import sympy as sp

st.set_page_config(page_title="Calculadora paso a paso", page_icon="🧮", layout="wide")

x = sp.Symbol('x')
y = sp.Symbol('y')


def fmt(v):
    try:
        if v.is_Integer:
            return str(int(v))
        if v.is_Rational:
            return f"{int(v.p)}/{int(v.q)}"
        if v.is_Float:
            r = round(float(v), 6)
            return str(int(r)) if r == int(r) else f"{r:g}"
        return str(v)
    except Exception:
        return str(v)


def pasos_derivada(expr):
    pasos = []
    terminos = sp.Add.make_args(expr)
    pasos.append(("¿Qué vamos a hacer?", f"f(x) = {sp.latex(expr)}",
                  "Derivar es encontrar la función que dice qué tan rápido cambia f(x)."))
    if len(terminos) > 1:
        pasos.append(("Regla de la suma",
                      f"\\frac{{d}}{{dx}}\\left({sp.latex(expr)}\\right) = " +
                      " + ".join(f"\\frac{{d}}{{dx}}\\left({sp.latex(t)}\\right)" for t in terminos),
                      "Se deriva cada término por separado y se suman."))
    for idx, t in enumerate(terminos, 1):
        dt = sp.diff(t, x)
        if t.is_Mul:
            fs = sp.Mul.make_args(t)
            dep = [f for f in fs if f.has(x)]
            if len(dep) >= 2:
                u, v = dep[0], sp.Mul(*dep[1:])
                du, dv = sp.diff(u, x), sp.diff(v, x)
                pasos.append((f"Término {idx}: Regla del producto",
                              f"\\frac{{d}}{{dx}}({sp.latex(t)}) = \\frac{{d}}{{dx}}({sp.latex(u)})·{sp.latex(v)} + {sp.latex(u)}·\\frac{{d}}{{dx}}({sp.latex(v)})",
                              f"u = {fmt(u)}, v = {fmt(v)}. (u·v)' = u'v + uv'."))
                pasos.append(("  → derivada de u", f"\\frac{{d}}{{dx}}({sp.latex(u)}) = {sp.latex(du)}", "Regla de u."))
                pasos.append(("  → derivada de v", f"\\frac{{d}}{{dx}}({sp.latex(v)}) = {sp.latex(dv)}", "Regla de v."))
                pasos.append(("  → sustituir", f"{sp.latex(du)}·{sp.latex(v)} + {sp.latex(u)}·{sp.latex(dv)} = {sp.latex(dt)}", "Sustituir y simplificar."))
                continue
        if t.is_Function and t.args[0] != x:
            fe, arg = t.func, t.args[0]
            da, de = sp.diff(arg, x), fe(x).diff(x)
            pasos.append((f"Término {idx}: Regla de la cadena",
                          f"\\frac{{d}}{{dx}}({sp.latex(t)}) = \\frac{{d}}{{dx}}({fe}\\left({sp.latex(arg)}\\right)) · \\frac{{d}}{{dx}}({sp.latex(arg)})",
                          f"Externa: {fe}, interna: {fmt(arg)}."))
            pasos.append(("  → derivada externa", f"{sp.latex(de.subs(x, arg))} · \\frac{{d}}{{dx}}({sp.latex(arg)})", "Externa evaluada en el argumento."))
            pasos.append(("  → derivada interna", f"\\frac{{d}}{{dx}}({sp.latex(arg)}) = {sp.latex(da)}", "Derivar el argumento."))
            pasos.append(("  → resultado", f"{sp.latex(dt)}", "Multiplicar externa por interna."))
            continue
        if t.is_constant():
            pasos.append((f"Término {idx}: Constante", f"\\frac{{d}}{{dx}}({sp.latex(t)}) = 0", "Un número fijo no cambia."))
        elif t.is_polynomial(x):
            pasos.append((f"Término {idx}: Potencia", f"\\frac{{d}}{{dx}}({sp.latex(t)}) = {sp.latex(dt)}", "Baja el exponente y réstale 1."))
        elif t.has(sp.sin) or t.has(sp.cos):
            pasos.append((f"Término {idx}: Trigonométrica", f"\\frac{{d}}{{dx}}({sp.latex(t)}) = {sp.latex(dt)}", "d/dx(sin)=cos, d/dx(cos)=−sin."))
        elif t.has(sp.exp):
            pasos.append((f"Término {idx}: Exponencial", f"\\frac{{d}}{{dx}}({sp.latex(t)}) = {sp.latex(dt)}", "d/dx(e^x) = e^x."))
        else:
            pasos.append((f"Término {idx}: Estándar", f"\\frac{{d}}{{dx}}({sp.latex(t)}) = {sp.latex(dt)}", "Regla estándar."))
    pasos.append(("Resultado final", f"f'(x) = {sp.latex(sp.diff(expr, x))}", "Suma de todos los resultados."))
    return pasos


def pasos_matriz(M):
    pasos = [("Matriz original", ("matriz", M.copy()), f"Matriz {M.rows}x{M.cols}.")]
    if M.rows != M.cols:
        raise ValueError("Solo matrices cuadradas.")
    A = M.copy()
    n = A.rows
    det = sp.Integer(1)
    pasos.append(("¿Qué es el determinante?", ("formula", "\\det(A)"),
                  "Convertimos la matriz en triangular y multiplicamos la diagonal."))
    if n == 2:
        a, b, c, d = A[0,0], A[0,1], A[1,0], A[1,1]
        pasos.append(("Fórmula 2x2", ("formula", f"\\det = ({sp.latex(a)})·({sp.latex(d)}) - ({sp.latex(b)})·({sp.latex(c)})"), "a·d − b·c."))
        detv = a*d - b*c
        pasos.append(("Resultado", ("formula", f"\\det = {sp.latex(detv)}"), "Determinante."))
        return detv, pasos
    pasos.append(("¿Qué es un pivote?", ("formula", "\\text{Pivote} = A_{1,1}"),
                  "El pivote es el número en la diagonal de la columna actual."))
    for col in range(n):
        pf = next((f for f in range(col, n) if A[f, col] != 0), None)
        if pf is None:
            pasos.append((f"Columna {col+1}: sin pivote", ("formula", "0"), "Columna cero, det = 0."))
            return sp.Integer(0), pasos
        if pf != col:
            A.row_swap(col, pf)
            det = -det
            pasos.append((f"Paso {len(pasos)}: Intercambiar filas", ("matriz", A.copy()),
                          f"Fila {col+1} ↔ Fila {pf+1}. Acumulador = {fmt(det)}."))
        piv = A[col, col]
        det *= piv
        pasos.append((f"Paso {len(pasos)}: Pivote de columna {col+1} = {fmt(piv)}", ("matriz", A.copy()),
                      f"Pivote = {fmt(piv)}. Acumulador = {fmt(det)}."))
        for fila in range(col+1, n):
            if A[fila, col] != 0:
                fac = A[fila, col] / piv
                antes = [A[fila, j] for j in range(n)]
                pivrow = [A[col, j] for j in range(n)]
                M_antes = A.copy()
                A[fila, :] = A[fila, :] - fac * A[col, :]
                desp = [A[fila, j] for j in range(n)]
                lineas = [f"F{fila+1} ← F{fila+1} − ({fmt(fac)})·F{col+1}",
                          f"Factor = {fmt(fac)} porque {fmt(antes[col])} / {fmt(piv)} = {fmt(fac)}",
                          "Cálculo celda por celda:"]
                for j in range(n):
                    lineas.append(f"  Col {j+1}: {fmt(antes[j])} − ({fmt(fac)})·({fmt(pivrow[j])}) = {fmt(desp[j])}")
                pasos.append((f"Paso {len(pasos)}: Eliminar fila {fila+1}",
                              ("matriz_resaltada", M_antes, A.copy(), fila, col, col),
                              "\n".join(lineas)))
    pasos.append(("Determinante final", ("formula", f"\\det = {sp.latex(det)}"), f"det = {fmt(det)}."))
    return det, pasos


def parsear_2x2(texto):
    partes = [p.strip() for p in texto.replace(',', ';').split(';') if p.strip()]
    if len(partes) != 2:
        raise ValueError("Solo 2 ecuaciones. Ej: 2*x + 3*y = 7; x - y = 1")
    ecs = []
    for p in partes:
        if '=' not in p:
            raise ValueError("Cada ecuación debe tener '='")
        izq, der = p.split('=', 1)
        ecs.append(sp.sympify(izq) - sp.sympify(der))
    a, b, c = ecs[0].coeff(x), ecs[0].coeff(y), -ecs[0].subs({x: 0, y: 0})
    d, e, f = ecs[1].coeff(x), ecs[1].coeff(y), -ecs[1].subs({x: 0, y: 0})
    return a, b, c, d, e, f


def pasos_sustitucion(texto):
    a, b, c, d, e, f = parsear_2x2(texto)
    pasos = [("Ecuación 1", f"{sp.latex(a)}x + {sp.latex(b)}y = {sp.latex(c)}", "Primera ecuación."),
             ("Ecuación 2", f"{sp.latex(d)}x + {sp.latex(e)}y = {sp.latex(f)}", "Segunda ecuación."),
             ("Método: Sustitución", "\\mathrm{Despejar\\ y\\ sustituir}", "Despejamos una variable.")]
    if b != 0 and a != 0:
        xe = (c - b*y) / a
        pasos.append(("Despejar x", f"x = ({sp.latex(c)} - {sp.latex(b)}y) / {sp.latex(a)}", f"x = ({fmt(c)} - {fmt(b)}y) / {fmt(a)}."))
        ec2 = d*xe + e*y - f
        pasos.append(("Sustituir en ec. 2", f"{sp.latex(d)}(({sp.latex(c)} - {sp.latex(b)}y) / {sp.latex(a)}) + {sp.latex(e)}y = {sp.latex(f)}", "Reemplazamos x."))
        sy = sp.solve(ec2, y)[0]
        pasos.append(("Resolver y", f"y = {sp.latex(sy)}", f"y = {fmt(sy)}."))
        sx = xe.subs(y, sy)
        pasos.append(("Hallar x", f"x = {sp.latex(sx)}", f"x = {fmt(sx)}."))
        return sx, sy, pasos
    raise ValueError("No se pudo despejar x.")


def pasos_igualacion(texto):
    a, b, c, d, e, f = parsear_2x2(texto)
    pasos = [("Ecuación 1", f"{sp.latex(a)}x + {sp.latex(b)}y = {sp.latex(c)}", "Primera ecuación."),
             ("Ecuación 2", f"{sp.latex(d)}x + {sp.latex(e)}y = {sp.latex(f)}", "Segunda ecuación."),
             ("Método: Igualación", "\\mathrm{Despejar\\ e\\ igualar}", "Despejamos la misma variable e igualamos.")]
    if b != 0 and e != 0 and a != 0 and d != 0:
        x1 = (c - b*y) / a
        x2 = (f - e*y) / d
        pasos.append(("Despejar x en ambas", f"x = ({sp.latex(c)} - {sp.latex(b)}y) / {sp.latex(a)} \\ ; \\ x = ({sp.latex(f)} - {sp.latex(e)}y) / {sp.latex(d)}", "Despejamos x de las dos."))
        pasos.append(("Igualar", f"({sp.latex(c)} - {sp.latex(b)}y) / {sp.latex(a)} = ({sp.latex(f)} - {sp.latex(e)}y) / {sp.latex(d)}", "Como ambas valen x, las igualamos."))
        sy = sp.solve(sp.Eq(x1, x2), y)[0]
        pasos.append(("Resolver y", f"y = {sp.latex(sy)}", f"y = {fmt(sy)}."))
        sx = x1.subs(y, sy)
        pasos.append(("Hallar x", f"x = {sp.latex(sx)}", f"x = {fmt(sx)}."))
        return sx, sy, pasos
    raise ValueError("No se pudo despejar x en ambas.")


def pasos_reduccion(texto):
    a, b, c, d, e, f = parsear_2x2(texto)
    pasos = [("Ecuación 1", f"{sp.latex(a)}x + {sp.latex(b)}y = {sp.latex(c)}", "Primera ecuación."),
             ("Ecuación 2", f"{sp.latex(d)}x + {sp.latex(e)}y = {sp.latex(f)}", "Segunda ecuación."),
             ("Método: Reducción", "\\mathrm{Multiplicar\\ y\\ sumar}", "Multiplicamos para cancelar una variable.")]
    m1, m2 = d, -a
    pasos.append(("Multiplicar", f"Ec1 \\cdot {sp.latex(m1)} \\ ; \\ Ec2 \\cdot {sp.latex(m2)}", f"Ec1 × {fmt(m1)}, Ec2 × {fmt(m2)}."))
    a1, b1, c1 = a*m1, b*m1, c*m1
    a2, b2, c2 = d*m2, e*m2, f*m2
    pasos.append(("Sumar", f"({sp.latex(a1)}x + {sp.latex(b1)}y) + ({sp.latex(a2)}x + {sp.latex(b2)}y) = {sp.latex(c1)} + {sp.latex(c2)}", "Los términos en x se cancelan."))
    sy_val = c1 + c2
    sy_den = b1 + b2
    sy = sy_val / sy_den
    pasos.append(("Resolver y", f"{sp.latex(sy_den)}y = {sp.latex(sy_val)} \\Rightarrow y = {sp.latex(sy)}", f"y = {fmt(sy)}."))
    sx = (c - b*sy) / a
    pasos.append(("Hallar x", f"x = ({sp.latex(c)} - {sp.latex(b)}({sp.latex(sy)})) / {sp.latex(a)} = {sp.latex(sx)}", f"x = {fmt(sx)}."))
    return sx, sy, pasos


def pasos_matrices_sistema(texto):
    partes = [p.strip() for p in texto.replace(',', ';').split(';') if p.strip()]
    ecs = []
    for p in partes:
        izq, der = p.split('=', 1)
        ecs.append(sp.sympify(izq) - sp.sympify(der))
    variables = sorted(set().union(*[e.free_symbols for e in ecs]), key=lambda s: s.name)
    filas = []
    for e in ecs:
        coefs = [e.coeff(v) for v in variables]
        const = e.subs({v: 0 for v in variables})
        filas.append(coefs + [-const])
    A = sp.Matrix(filas)
    pasos = [("¿Qué vamos a hacer?", ("formula", "\\mathrm{Sistema\\ de\\ ecuaciones}"),
              f"{len(ecs)} ecuaciones con {len(variables)} variables. Eliminación gaussiana.")]
    for i, e in enumerate(ecs, 1):
        pasos.append((f"Ecuación {i}", ("formula", f"{sp.latex(e)} = 0"), f"Ecuación {i}."))
    pasos.append(("Matriz aumentada", ("matriz", A.copy()), "Cada fila es una ecuación."))
    n, m = A.rows, len(variables)
    for col in range(m):
        pf = next((f for f in range(col, n) if A[f, col] != 0), None)
        if pf is None:
            continue
        if pf != col:
            A.row_swap(col, pf)
            pasos.append((f"Paso {len(pasos)}: Intercambiar filas", ("matriz", A.copy()), "Intercambiamos para tener pivote."))
        piv = A[col, col]
        if piv != 1:
            A[col, :] = A[col, :] / piv
            pasos.append((f"Paso {len(pasos)}: Normalizar fila {col+1}", ("matriz", A.copy()), f"Fila {col+1} / {fmt(piv)} para que el pivote sea 1."))
        for fila in range(n):
            if fila != col and A[fila, col] != 0:
                fac = A[fila, col]
                A[fila, :] = A[fila, :] - fac * A[col, :]
                pasos.append((f"Paso {len(pasos)}: Eliminar fila {fila+1}", ("matriz", A.copy()), f"F{fila+1} ← F{fila+1} − ({fmt(fac)})·F{col+1}."))
    sol = {v: A[i, -1] for i, v in enumerate(variables) if i < A.rows}
    return sol, pasos


# ============================================================
# INTERFAZ
# ============================================================
st.title("🧮 Calculadora paso a paso")
st.caption("Derivadas · Matrices · Ecuaciones lineales")

modo = st.selectbox("Modo", ["Derivada", "Matriz (determinante)", "Ecuación lineal"])

if modo == "Derivada":
    texto = st.text_input("Escribe f(x):", value="x**2 + 3*x")
    if st.button("Calcular paso a paso", type="primary"):
        try:
            expr = sp.sympify(texto, locals={'x': x})
            pasos = pasos_derivada(expr)
            st.subheader("Desarrollo")
            for i, (tit, cont, expl) in enumerate(pasos, 1):
                st.markdown(f"**Paso {i} — {tit}**")
                st.latex(cont)
                st.caption(expl)
            st.success("Resultado final")
            st.latex(f"f'(x) = {sp.latex(sp.diff(expr, x))}")
        except Exception as e:
            st.error(f"Error: {e}")

elif modo == "Matriz (determinante)":
    n = st.number_input("Tamaño (n):", min_value=2, max_value=6, value=3, step=1)
    st.markdown("Ingresa los valores:")
    valores = []
    for i in range(int(n)):
        cols = st.columns(int(n))
        fila = []
        for j in range(int(n)):
            with cols[j]:
                val = st.text_input(f"({i+1},{j+1})", value="0", key=f"m_{i}_{j}")
                fila.append(val)
        valores.append(fila)
    if st.button("Calcular paso a paso", type="primary"):
        try:
            M = sp.Matrix([[sp.sympify(v) for v in fila] for fila in valores])
            det, pasos = pasos_matriz(M)
            st.subheader("Desarrollo")
            for i, (tit, cont, expl) in enumerate(pasos, 1):
                st.markdown(f"**Paso {i} — {tit}**")
                tipo = cont[0]
                if tipo == "formula":
                    st.latex(cont[1])
                elif tipo == "matriz":
                    st.latex(sp.latex(cont[1]))
                elif tipo == "matriz_resaltada":
                    _, M_antes, M_desp, _, _, _ = cont
                    st.latex(sp.latex(M_antes) + " \\rightarrow " + sp.latex(M_desp))
                st.caption(expl)
            st.success("Determinante final")
            st.latex(f"\\det = {sp.latex(det)}")
        except Exception as e:
            st.error(f"Error: {e}")

elif modo == "Ecuación lineal":
    texto = st.text_input("Sistema (separa con ';'):", value="2*x + 3*y = 7; x - y = 1")
    metodo = st.selectbox("Método", ["Sustitución", "Igualación", "Reducción", "Matrices (Gauss)"])
    if st.button("Calcular paso a paso", type="primary"):
        try:
            if metodo == "Sustitución":
                sx, sy, pasos = pasos_sustitucion(texto)
                resultado = f"x = {sp.latex(sx)}, \\; y = {sp.latex(sy)}"
            elif metodo == "Igualación":
                sx, sy, pasos = pasos_igualacion(texto)
                resultado = f"x = {sp.latex(sx)}, \\; y = {sp.latex(sy)}"
            elif metodo == "Reducción":
                sx, sy, pasos = pasos_reduccion(texto)
                resultado = f"x = {sp.latex(sx)}, \\; y = {sp.latex(sy)}"
            else:
                sol, pasos = pasos_matrices_sistema(texto)
                resultado = ", \\; ".join(f"{v} = {sp.latex(sol[v])}" for v in sol)
            st.subheader("Desarrollo")
            for i, (tit, cont, expl) in enumerate(pasos, 1):
                st.markdown(f"**Paso {i} — {tit}**")
                if isinstance(cont, tuple):
                    if cont[0] == "formula":
                        st.latex(cont[1])
                    elif cont[0] == "matriz":
                        st.latex(sp.latex(cont[1]))
                else:
                    st.latex(cont)
                st.caption(expl)
            st.success("Solución")
            st.latex(resultado)
        except Exception as e:
            st.error(f"Error: {e}")