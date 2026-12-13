using System;
using System.IO;
using System.Diagnostics;
using System.Windows.Forms;
using System.Reflection;
[assembly: AssemblyTitle("大学城漫游")]
[assembly: AssemblyProduct("GDUT Campus Walk")]
[assembly: AssemblyDescription("本地校园漫游启动器")]
[assembly: AssemblyVersion("1.0.0.0")]
static class CampusWalk {
    [STAThread] static int Main(string[] args) {
        string root = AppDomain.CurrentDomain.BaseDirectory;
        string folder = Path.Combine(root, "Windows");
        string binary = Path.Combine(folder, "GDUT.exe");
        bool test = args.Length == 1 && args[0] == "--verify";
        try {
            if (!File.Exists(binary) || !File.Exists(Path.ChangeExtension(binary,".pck")))
                throw new FileNotFoundException("找不到 Windows 文件夹中的 GDUT.exe 或 GDUT.pck。请将启动器放回项目根目录。");
            var options = new ProcessStartInfo(binary) {WorkingDirectory=folder,UseShellExecute=false};
            string cache=Path.Combine(folder,"Local");
            foreach (string variable in new[]{"APPDATA","LOCALAPPDATA","TEMP","TMP","CUDA_CACHE_PATH"}) {
                string p=Path.Combine(cache, variable);
                Directory.CreateDirectory(p);
                options.EnvironmentVariables[variable]=p;
            }
            if (test) {
                options.Arguments="--headless --quit-after 350 --log-file \""+Path.Combine(cache,"verify.log")+"\" -- verify";
                options.CreateNoWindow=true;
                options.WindowStyle=ProcessWindowStyle.Hidden;
            }
            using(var game=Process.Start(options)) {
                if(!test)return 0;
                game.WaitForExit();
                return game.ExitCode;
            }
        }catch(Exception ex) {
            if(!test) MessageBox.Show(ex.Message, "大学城漫游",MessageBoxButtons.OK,MessageBoxIcon.Information);
            return 1;
        }
    }
}
