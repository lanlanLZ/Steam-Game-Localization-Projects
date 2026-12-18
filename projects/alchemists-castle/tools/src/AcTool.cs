// AcTool - Cecil-based patcher/utility for Alchemist's Castle localization.
// usage:
//   AcTool.exe refs <dll>
//   AcTool.exe patch-start <in.dll> <out.dll>
//   AcTool.exe patch-lang  <in.dll> <out.dll>
//   AcTool.exe patch-dialog <in.dll> <out.dll>
using System;
using System.Collections.Generic;
using System.Linq;
using Mono.Cecil;
using Mono.Cecil.Cil;

class AcTool
{
    static string RefDir;

    static AssemblyDefinition Read(string path)
    {
        var res = new DefaultAssemblyResolver();
        if (!string.IsNullOrEmpty(RefDir)) res.AddSearchDirectory(RefDir);
        res.AddSearchDirectory(System.IO.Path.GetDirectoryName(System.IO.Path.GetFullPath(path)));
        var rp = new ReaderParameters { AssemblyResolver = res, ReadingMode = ReadingMode.Deferred };
        return AssemblyDefinition.ReadAssembly(path, rp);
    }

    static int Main(string[] args)
    {
        try
        {
            var list = new List<string>();
            foreach (var a in args)
            {
                if (a.StartsWith("--refdir=")) { RefDir = a.Substring(9).Trim('"'); continue; }
                list.Add(a);
            }
            args = list.ToArray();
            if (args.Length == 0) { Help(); return 2; }
            switch (args[0])
            {
                case "refs": return Refs(args[1]);
                case "patch-start": return PatchStart(args[1], args[2]);
                case "patch-lang": return PatchLang(args[1], args[2]);
                case "patch-dialog": return PatchDialog(args[1], args[2]);
                case "verify": return Verify(args[1]);
                default: Help(); return 2;
            }
        }
        catch (Exception e)
        {
            Console.Error.WriteLine("ERROR: " + e);
            return 1;
        }
    }

    static void Help()
    {
        Console.WriteLine("usage:");
        Console.WriteLine("  AcTool.exe [--refdir=<managedDir>] refs <dll>");
        Console.WriteLine("  AcTool.exe [--refdir=<managedDir>] patch-start <in.dll> <out.dll>");
        Console.WriteLine("  AcTool.exe [--refdir=<managedDir>] patch-lang  <in.dll> <out.dll>");
        Console.WriteLine("  AcTool.exe [--refdir=<managedDir>] patch-dialog <in.dll> <out.dll>");
        Console.WriteLine("  AcTool.exe verify <dll>");
    }

    static int Refs(string path)
    {
        var asm = AssemblyDefinition.ReadAssembly(path);
        Console.WriteLine("assembly : " + asm.Name.FullName);
        Console.WriteLine("runtime  : " + asm.MainModule.Runtime);
        Console.WriteLine("mvid     : " + asm.MainModule.Mvid);
        foreach (var r in asm.MainModule.AssemblyReferences)
            Console.WriteLine("ref      : " + r.FullName);
        return 0;
    }

    static TypeDefinition FindType(ModuleDefinition m, string fullName)
    {
        var t = m.GetType(fullName);
        if (t == null)
        {
            // fall back to manual scan (handles weird nesting)
            t = m.Types.SelectMany(AllTypes).FirstOrDefault(x => x.FullName == fullName);
        }
        if (t == null) throw new Exception("type not found: " + fullName);
        return t;
    }

    static IEnumerable<TypeDefinition> AllTypes(TypeDefinition t)
    {
        yield return t;
        foreach (var n in t.NestedTypes)
            foreach (var x in AllTypes(n))
                yield return x;
    }

    static MethodDefinition FindMethod(TypeDefinition t, string name)
    {
        var m = t.Methods.FirstOrDefault(x => x.Name == name && x.HasBody);
        if (m == null) throw new Exception("method not found: " + t.FullName + "::" + name);
        return m;
    }

    // Create a reference to ACChinese.Bootstrap.<name> in the target module.
    static MethodReference BootstrapRef(ModuleDefinition m, string name, TypeReference returnType, params TypeReference[] pars)
    {
        var asmRef = m.AssemblyReferences.FirstOrDefault(r => r.Name == "ACChinese");
        if (asmRef == null)
        {
            asmRef = new AssemblyNameReference("ACChinese", new Version(1, 0, 0, 0));
            m.AssemblyReferences.Add(asmRef);
        }
        var t = new TypeReference("ACChinese", "Bootstrap", m, asmRef, true);
        var md = new MethodReference(name, returnType, t) { HasThis = false };
        foreach (var p in pars) md.Parameters.Add(new ParameterDefinition(p));
        return md;
    }


    static int Verify(string path)
    {
        var asm = Read(path);
        int types = 0, methods = 0, bad = 0;
        foreach (var t in AllTypesRecursive(asm.MainModule))
        {
            types++;
            foreach (var meth in t.Methods)
            {
                if (!meth.HasBody) continue;
                methods++;
                var body = meth.Body;
                var ins = body.Instructions;
                if (ins.Count == 0) { Console.WriteLine("EMPTY BODY " + t.FullName + "::" + meth.Name); bad++; continue; }
                var set = new HashSet<Instruction>(ins);
                for (int i = 0; i < ins.Count; i++)
                {
                    var op = ins[i].OpCode.OperandType;
                    if (op == OperandType.InlineBrTarget || op == OperandType.ShortInlineBrTarget)
                    {
                        var target = ins[i].Operand as Instruction;
                        if (target == null || !set.Contains(target))
                        {
                            Console.WriteLine("BAD BRANCH " + t.FullName + "::" + meth.Name + " at " + ins[i].Offset);
                            bad++;
                        }
                    }
                    if (op == OperandType.InlineSwitch)
                    {
                        var arr = ins[i].Operand as Instruction[];
                        if (arr == null) { bad++; continue; }
                        foreach (var a in arr) if (a == null || !set.Contains(a)) { Console.WriteLine("BAD SWITCH " + t.FullName + "::" + meth.Name); bad++; break; }
                    }
                }
                foreach (var eh in body.ExceptionHandlers)
                {
                    if (eh.TryStart == null || eh.HandlerStart == null || !set.Contains(eh.TryStart) || !set.Contains(eh.HandlerStart))
                    { Console.WriteLine("BAD EH " + t.FullName + "::" + meth.Name); bad++; }
                }
            }
        }
        Console.WriteLine("types=" + types + " methodsWithBody=" + methods + " problems=" + bad);
        return bad == 0 ? 0 : 3;
    }

    static IEnumerable<TypeDefinition> AllTypesRecursive(ModuleDefinition m)
    {
        foreach (var t in m.Types)
            foreach (var x in AllTypes(t))
                yield return x;
    }
    static int PatchStart(string inPath, string outPath)
    {
        var asm = Read(inPath);
        var m = asm.MainModule;
        var ui = FindType(m, "UIManager");
        var start = FindMethod(ui, "Start");
        var body = start.Body;
        var il = body.GetILProcessor();
        var init = BootstrapRef(m, "Init", m.TypeSystem.Void);
        il.InsertBefore(body.Instructions[0], Instruction.Create(OpCodes.Call, init));
        Console.WriteLine("patched UIManager::Start (first instr now: " + body.Instructions[0] + ")");
        asm.Write(outPath);
        Console.WriteLine("written: " + outPath);
        return 0;
    }

    static int PatchLang(string inPath, string outPath)
    {
        var asm = Read(inPath);
        var m = asm.MainModule;
        var op = FindType(m, "OptionsPanel");
        var meth = FindMethod(op, "OnLanguageChanged");
        if (meth.Parameters.Count != 1 || meth.Parameters[0].ParameterType.MetadataType != MetadataType.Int32)
            throw new Exception("OnLanguageChanged signature unexpected");
        var body = meth.Body;
        var il = body.GetILProcessor();
        var tryHandle = BootstrapRef(m, "TryHandleLanguageIndex", m.TypeSystem.Boolean, m.TypeSystem.Int32);
        // new ret target appended right before the final ret of the method
        var final = body.Instructions[body.Instructions.Count - 1];
        if (final.OpCode.Code != Code.Ret) throw new Exception("method does not end with ret");
        var ret = Instruction.Create(OpCodes.Ret);
        il.InsertBefore(final, ret);
        il.InsertBefore(body.Instructions[0], Instruction.Create(OpCodes.Ldarg_1));
        il.InsertBefore(body.Instructions[1], Instruction.Create(OpCodes.Call, tryHandle));
        il.InsertBefore(body.Instructions[2], Instruction.Create(OpCodes.Brtrue, ret));
        Console.WriteLine("patched OptionsPanel::OnLanguageChanged");
        asm.Write(outPath);
        Console.WriteLine("written: " + outPath);
        return 0;
    }

    static int PatchDialog(string inPath, string outPath)
    {
        var asm = Read(inPath);
        var m = asm.MainModule;
        var dp = FindType(m, "DialogPanel");
        var meth = FindMethod(dp, "SetMessage");
        if (meth.Parameters.Count != 2 || meth.Parameters[1].ParameterType.FullName != "UnityEngine.Sprite")
            throw new Exception("SetMessage signature unexpected");
        var body = meth.Body;
        var il = body.GetILProcessor();
        var tryDialog = BootstrapRef(m, "TryDialogMessage", m.TypeSystem.Boolean,
            m.TypeSystem.Object, m.TypeSystem.String, meth.Parameters[1].ParameterType);

        var final = body.Instructions[body.Instructions.Count - 1];
        if (final.OpCode.Code != Code.Ret) throw new Exception("method does not end with ret");
        var ret = Instruction.Create(OpCodes.Ret);
        il.InsertBefore(final, ret);
        il.InsertBefore(body.Instructions[0], Instruction.Create(OpCodes.Ldarg_0));
        il.InsertBefore(body.Instructions[1], Instruction.Create(OpCodes.Ldarg_1));
        il.InsertBefore(body.Instructions[2], Instruction.Create(OpCodes.Ldarg_2));
        il.InsertBefore(body.Instructions[3], Instruction.Create(OpCodes.Call, tryDialog));
        il.InsertBefore(body.Instructions[4], Instruction.Create(OpCodes.Brtrue, ret));
        Console.WriteLine("patched DialogPanel::SetMessage (first instr now: " + body.Instructions[0] + ")");
        asm.Write(outPath);
        Console.WriteLine("written: " + outPath);
        return 0;
    }
}
