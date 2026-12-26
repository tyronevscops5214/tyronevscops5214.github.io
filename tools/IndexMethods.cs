using System;
using System.Linq;
using Mono.Cecil;

internal static class IndexMethods
{
    private static void Main(string[] args)
    {
        using (var assembly = ModuleDefinition.ReadModule(args[0]))
        {
            foreach (string name in args.Skip(1))
            {
                var type = assembly.GetType(name);
                if (type == null)
                {
                    Console.Error.WriteLine("Type unavailable: " + name);
                    continue;
                }

                foreach (var method in type.Methods.Where(method =>
                    method.HasBody && !method.IsConstructor &&
                    method.Body.Instructions.Any(instruction =>
                        instruction.Operand is FieldReference field &&
                        field.Name.StartsWith("NativeMethodInfoPtr_", StringComparison.Ordinal))))
                {
                    string parameters = string.Join(", ", method.Parameters.Select(parameter =>
                        parameter.ParameterType.FullName + " " + parameter.Name));
                    string signature = (method.IsStatic ? "static " : "") +
                        method.ReturnType.FullName + " " + method.Name + "(" + parameters + ")";
                    Console.WriteLine(type.FullName + "\t" + method.Name + "\t" + signature);
                }
            }
        }
    }
}
