#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CI-проверка SHACL-контракта (без исходников TS): TBox + фикстуры."""
import os, sys
from rdflib import Graph, Namespace, RDF

HERE = os.path.dirname(os.path.abspath(__file__))
SH = Namespace("http://www.w3.org/ns/shacl#")

def run(shapes, data):
    from pyshacl import validate
    conforms, rg, _ = validate(data, shacl_graph=shapes, inference="rdfs",
                               abort_on_first=False, allow_infos=False, allow_warnings=False)
    msgs = []
    if not conforms:
        for res in rg.subjects(RDF.type, SH.ValidationResult):
            msgs.append(str(rg.value(res, SH.resultMessage)))
    return conforms, msgs

def main():
    shapes = Graph().parse(os.path.join(HERE, "shapes.ttl"), format="turtle")
    tbox = Graph().parse(os.path.join(HERE, "mining.ttl"), format="turtle")
    ok = fail = False
    c, m = run(shapes, tbox)
    print("TBox SHACL:", "OK" if c else "FAIL (%d)" % len(m))
    for x in m[:10]: print("  -", x)
    c_ok, m_ok = run(shapes, tbox + Graph().parse(os.path.join(HERE, "fixtures", "reserves-ok.ttl"), format="turtle"))
    print("fixtures/reserves-ok:", "OK" if c_ok else "FAIL")
    c_bad, m_bad = run(shapes, tbox + Graph().parse(os.path.join(HERE, "fixtures", "reserves-bad.ttl"), format="turtle"))
    caught = (not c_bad) and any("Proven" in x for x in m_bad)
    print("fixtures/reserves-bad:", "OK (violation caught)" if caught else "FAIL (rule not enforced)")
    bad = (not c) or (not c_ok) or (not caught)

    abox_path = os.path.join(HERE, "abox.ttl")
    shi_path = os.path.join(HERE, "shapes-instances.ttl")
    if os.path.exists(abox_path) and os.path.exists(shi_path):
        shapes2 = shapes + Graph().parse(shi_path, format="turtle")
        abox = Graph().parse(abox_path, format="turtle")
        c_ab, m_ab = run(shapes2, tbox + abox)
        print("ABox SHACL:", "OK (%d triplets)" % len(abox) if c_ab else "FAIL (%d)" % len(m_ab))
        for x in m_ab[:10]:
            print("  -", x)
        if not c_ab:
            bad = True

    print("RESULT:", "FAIL" if bad else "PASS")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
