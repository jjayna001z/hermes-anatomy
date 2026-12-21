import json
def dump(g):
    J=lambda v: json.dumps(v, ensure_ascii=False)
    o=["{", f'  "about": {J(g["about"])},', '  "lessons": {']
    ks=list(g["lessons"])
    for i,k in enumerate(ks):
        L=g["lessons"][k]
        o.append(f'    {J(k)}: {{'); o.append('      "terms": [')
        T=L["terms"]
        for j,t in enumerate(T):
            o.append("        { " + ", ".join(f"{J(a)}: {J(b)}" for a,b in t.items()) + " }" + ("," if j<len(T)-1 else ""))
        o.append("      ],"); o.append(f'      "seeAlso": {J(L["seeAlso"])}')
        o.append("    }" + ("," if i<len(ks)-1 else ""))
    o += ["  }", "}"]
    return "\n".join(o)+"\n"
