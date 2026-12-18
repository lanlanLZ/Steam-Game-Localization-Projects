// Minimal IL dumper based on Mono.Cecil.
// usage: IlDump.exe <assembly.dll> [list|il] [regexFilter]
using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;
using Mono.Cecil;
using Mono.Cecil.Cil;

class IlDump
{
    static void Main(string[] args)
    {
        var path = args[0];
        var mode = args.Length > 1 ? args[1] : "list";
        var filter = args.Length > 2 ? new Regex(args[2], RegexOptions.IgnoreCase) : null;
        var asm = AssemblyDefinition.ReadAssembly(path, new ReaderParameters { ReadSymbols = false });
        if (mode == "strlit")
        {
            foreach (var mod in asm.Modules)
                foreach (var t in mod.GetTypes())
                    foreach (var m in t.Methods)
                    {
                        if (!m.HasBody) continue;
                        foreach (var ins in m.Body.Instructions)
                        {
                            if (ins.OpCode.Code != Mono.Cecil.Cil.Code.Ldstr) continue;
                            var v = ins.Operand as string;
                            if (v == null) continue;
                            if (filter.IsMatch(t.FullName + " " + v))
                                Console.WriteLine(t.FullName + "::" + m.Name + " =" + v);
                        }
                    }
            return;
        }
        if (mode == "xref")
        {
            foreach (var mod in asm.Modules)
                foreach (var t in mod.GetTypes())
                    foreach (var m in t.Methods)
                    {
                        if (!m.HasBody) continue;
                        foreach (var ins in m.Body.Instructions)
                        {
                            if (ins.Operand == null) continue;
                            var s = ins.Operand.ToString();
                            if (filter.IsMatch(s))
                                Console.WriteLine(t.FullName + "::" + m.Name + "  IL_" + ins.Offset.ToString("X4") + " " + ins.OpCode + " " + s);
                        }
                    }
            return;
        }
        foreach (var mod in asm.Modules)
        {
            foreach (var t in mod.GetTypes())
            {
                var typeMatch = filter == null || filter.IsMatch(t.FullName);
                if (filter != null && !typeMatch && !t.Methods.Any(m => filter.IsMatch(t.FullName + "::" + m.Name)))
                    continue;
                Console.WriteLine("=== TYPE " + t.FullName + (t.BaseType != null ? " : " + t.BaseType.FullName : ""));
                foreach (var f in t.Fields)
                    Console.WriteLine("  FIELD " + (f.IsStatic ? "static " : "") + f.FieldType.Name + " " + f.Name);
                foreach (var p in t.Properties)
                    Console.WriteLine("  PROP " + p.PropertyType.Name + " " + p.Name);
                if (mode == "list") continue;
                foreach (var m in t.Methods)
                {
                    if (filter != null && !typeMatch && !filter.IsMatch(t.FullName + "::" + m.Name)) continue;
                    Console.WriteLine("  --- METHOD " + m.FullName);
                    if (!m.HasBody) continue;
                    foreach (var v in m.Body.Variables)
                        Console.WriteLine("    loc " + v.Index + ": " + v.VariableType);
                    foreach (var ins in m.Body.Instructions)
                        Console.WriteLine("    IL_" + ins.Offset.ToString("X4") + " " + ins.OpCode + " " + Format(ins.Operand));
                }
            }
        }
    }

    static string Format(object o)
    {
        if (o == null) return "";
        var s = o as string;
        if (s != null) return "\"" + s.Replace("\n", "\\n").Replace("\r", "\\r") + "\"";
        return o.ToString();
    }
}
