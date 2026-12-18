p=r"__WORKSPACE__\probe\KoppProbe.cs"
s=open(p,encoding='utf8').read()
old='''                    sb.AppendLine(string.Format("[dc]{0} mat={1} verts={2} active={3} enabled={4} panel={5}",
                        d.name, MatName(Prop(d, "material")), vc, c.gameObject.activeInHierarchy,
                        r == null ? "?" : r.enabled.ToString(), PanelOf(c)));'''
new='''                    Material dm = Prop(d, "material") as Material;
                    sb.AppendLine(string.Format("[dc]{0} mat={1} verts={2} active={3} enabled={4} order={5} queue={6} panel={7}",
                        d.name, MatName(dm), vc, c.gameObject.activeInHierarchy,
                        r == null ? "?" : (r is MeshRenderer ? ((MeshRenderer)r).sortingOrder.ToString() : "?"),
                        dm == null ? -1 : dm.renderQueue, PanelOf(c)));'''
assert old in s
s=s.replace(old,new).replace('[BepInPlugin("kopp.probe", "Kopp Probe", "1.2")]','[BepInPlugin("kopp.probe", "Kopp Probe", "1.3")]')
open(p,'w',encoding='utf8').write(s)
print("patched probe source")
