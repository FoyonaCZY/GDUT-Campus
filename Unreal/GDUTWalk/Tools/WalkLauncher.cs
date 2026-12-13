using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.IO;
using System.Reflection;
using System.Windows.Forms;
using System.Web.Script.Serialization;
[assembly: AssemblyTitle("大学城漫游 · UE5")]
[assembly: AssemblyProduct("GDUTWalk")]
[assembly: AssemblyVersion("1.0.0.0")]

sealed partial class WalkLauncher:Form {
    const float W=1250, H=740;
    static string Root=AppDomain.CurrentDomain.BaseDirectory;
    static string ProjectDir { get { return Path.Combine(Root,@"Unreal\GDUTWalk"); } }
    string Project=Path.Combine(ProjectDir,"GDUTWalk.uproject");
    string Editor=@"D:\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe";
    string Cache=Path.Combine(Root,@"Unreal\cache");
    string[] places;
    double[][] loc;
    Image plan,day,evening,selected;
    string selectedPath="";
    bool showMap;
    int period;
    readonly string[] timeLabels={"晴天","傍晚","夜景"};
    readonly string[] levelSuffix={"","Evening","Night"};
    readonly string[] imageSuffix={"","_pm","_night"};
    int spot,hover=-1;
    Dictionary<int,RectangleF> hitList = new Dictionary<int,RectangleF>();
    readonly Color gold=Color.FromArgb(255,198,103);
    readonly Color darkInk=Color.FromArgb(11,38,41);
    readonly Color pale=Color.FromArgb(238,247,243);
    readonly Color muted=Color.FromArgb(190,211,210);
    public WalkLauncher() {
        Text="大学城漫游  /  广东工业大学";
        ClientSize=new Size((int)W,(int)H);
        MinimumSize=new Size(880,555);
        StartPosition=FormStartPosition.CenterScreen;
        BackColor=darkInk;
        DoubleBuffered=true;
        ResizeRedraw=true;
        KeyPreview=true;
        AutoScaleMode=AutoScaleMode.None;
        Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        var json=File.ReadAllText(Path.Combine(ProjectDir,@"SourceArt\starts.json"));
        var source=new JavaScriptSerializer().Deserialize<Dictionary<string,double[]>>(json);
        places=new string[source.Count];loc=new double[source.Count][];
        int n=0;foreach(var entry in source){places[n]=entry.Key;loc[n]=entry.Value;n++;}
        var engine=Path.Combine(Root,@"Unreal\EngineRoot.txt");
        if(File.Exists(engine))Editor=Path.Combine(File.ReadAllText(engine).Trim(),@"Engine\Binaries\Win64\UnrealEditor.exe");
        plan=LoadArt(@"game\Plan.png");
        day=LoadArt(@"views\UE5\SouthGate.png");
        evening=LoadArt(@"views\UE5\SouthGate_pm.png");
        showMap=day==null;
        LoadDisplay();
    }
    static Image LoadArt(string p){
        p=Path.Combine(Root,p);
        if(!File.Exists(p))return null;
        using(var file=Image.FromFile(p))return new Bitmap(file);
    }
    static GraphicsPath Rounded(RectangleF s,float radius){
        var p=new GraphicsPath();float d=2*radius;
        p.AddArc(s.Left,s.Top,d,d,180,90);
        p.AddArc(s.Right-d,s.Top,d,d,270,90);
        p.AddArc(s.Right-d,s.Bottom-d,d,d,0,90);
        p.AddArc(s.Left,s.Bottom-d,d,d,90,90);p.CloseFigure();return p;
    }
    void Tile(Graphics g,RectangleF r,Color c,int radius=9) {
        using(var p=Rounded(r,radius))using(var br=new SolidBrush(c))g.FillPath(br,p);
    }
    void LabelAt(Graphics g,string text,float x,float y,float sz,Color col,bool bold=false,bool middle=false){
        using(var font=new Font("Microsoft YaHei UI",sz,bold?FontStyle.Bold:FontStyle.Regular,GraphicsUnit.Pixel))
        using(var b=new SolidBrush(col))
        using(var format=new StringFormat()){
            format.Alignment=middle?StringAlignment.Center:StringAlignment.Near;
            format.LineAlignment=StringAlignment.Center;
            g.DrawString(text,font,b,x,y,format);
        }
    }
    void ButtonAt(Graphics g,int id,string txt,float x,float y,float w,float h,bool active=false){
        var rect=new RectangleF(x,y,w,h);
        hitList[id]=rect;
        Tile(g,rect,active?(hover==id?Color.FromArgb(255,220,146):gold):
            (hover==id?Color.FromArgb(61,93,97):Color.FromArgb(236,31,57,62)));
        LabelAt(g,txt,x+w/2,y+h/2,16,active?darkInk:pale,true,true);
    }
    void DrawMap(Graphics g){
        var frame=new RectangleF(24,36,834,607);
        Tile(g,new RectangleF(22,34,838,611),Color.FromArgb(74,98,99));
        if(plan!=null)g.DrawImage(plan,frame);
        LabelAt(g,"大学城校区",885,67,30,pale,true);
        bool extra=places.Length>pageSize;
        if(extra){
            ButtonAt(g,8,"全校",886,98,158,37,!closeViews);
            ButtonAt(g,9,"近景",1055,98,158,37,closeViews);
        }else LabelAt(g,"选择漫游起点",887,111,16,muted);
        var points=new List<PointF>();
        int first=closeViews?pageSize:0;
        for(int i=first;i<Math.Min(places.Length,first+pageSize);i++){
            var p=new PointF(frame.Left+frame.Width*(float)(loc[i][0]+1100)/2200,
                             frame.Top+frame.Height*(float)(loc[i][1]+800)/1600);
            var origin=p;
            for(int k=0;k<=64;k++) {
                bool clear=true;
                foreach(var q in points)if(Math.Pow(q.X-p.X,2)+Math.Pow(q.Y-p.Y,2)<34*34)clear=false;
                if(clear)break;
                double a=k*Math.PI/4;
                float distance=(1+k/8)*12;
                p.X=origin.X+(float)Math.Cos(a)*distance;
                p.Y=origin.Y+(float)Math.Sin(a)*distance;
            }
            points.Add(p);
            using(var pen=new Pen(darkInk,1.4f))g.DrawLine(pen,origin,p);
            var rect=new RectangleF(p.X-14,p.Y-14,28,28);
            bool sel=(i==spot||hover==100+i||hover==200+i);
            hitList[i+100]=rect;
            Tile(g,rect,sel?gold:darkInk,14);
            LabelAt(g,(i+1).ToString(),p.X,p.Y,13,sel?darkInk:pale,true,true);
            int row=i-first;
            ButtonAt(g,200+i,(i+1).ToString("00")+"  "+places[i],886+169*(row%2),(extra?147+45*(row/2):131+47*(row/2)),158,40,sel);
        }
        if(day!=null)ButtonAt(g,3,"返回",886,610,327,45);
        ButtonAt(g,4,timeLabels[period],27,667,121,47);
        ButtonAt(g,5,"画面   "+presets[quality],159,667,164,47);
        ButtonAt(g,7,DisplaySize(sizeIndex),334,667,191,47);
        LabelAt(g,"WASD  步行    Shift  快跑    鼠标  环顾",547,690,15,muted);
        LabelAt(g,"校外轮廓  © OpenStreetMap contributors · Overture · Q. Shi et al.  /  ODbL",28,724,12,muted);
        ButtonAt(g,2,"进入 "+places[spot],886,667,327,47,true);
    }
    Image Preview(){
        string file=@"views\UE5\Walk_"+(spot+1).ToString("00")+imageSuffix[period]+".png";
        if(selectedPath!=file){
            if(selected!=null)selected.Dispose();
            selected=LoadArt(file);
            selectedPath=file;
        }
        return selected??(period>0&&evening!=null?evening:day);
    }
    protected override void Dispose(bool disposing){
        if(disposing){
            if(selected!=null)selected.Dispose();
            if(day!=null)day.Dispose();
            if(evening!=null)evening.Dispose();
            if(plan!=null)plan.Dispose();
        }
        base.Dispose(disposing);
    }
    void Compose(Graphics g){
        hitList.Clear();
        g.InterpolationMode=InterpolationMode.HighQualityBicubic;
        g.SmoothingMode=SmoothingMode.AntiAlias;
        g.TextRenderingHint=TextRenderingHint.AntiAliasGridFit;
        g.Clear(Color.FromArgb(12,32,36));
        if(showMap||day==null){DrawMap(g);if(showOptions)DrawOptions(g);return;}
        Image pic=Preview();
        var zoom=Math.Max(W/pic.Width,H/pic.Height);
        float wide=pic.Width*zoom,tall=pic.Height*zoom;
        g.DrawImage(pic,(W-wide)/2,(H-tall)/2,wide,tall);
        using(var grad=new LinearGradientBrush(new RectangleF(0,348,W,H-347),Color.FromArgb(0,4,18,22),Color.FromArgb(249,4,18,22),90f)){
            grad.WrapMode=WrapMode.TileFlipY;
            g.FillRectangle(grad,0,348,W,H-347);
        }
        Tile(g,new RectangleF(54,492,5,23),gold,2);
        LabelAt(g,"广东工业大学   /   大学城校区",71,503,19,pale,true);
        LabelAt(g,"大学城漫游",50,557,46,pale,true);
        LabelAt(g,"WASD  步行     Shift  快跑     鼠标  环顾     G  画面设置     Alt + F4  退出",54,610,15,muted);
        ButtonAt(g,2,"开始漫游",54,641,167,53,true);
        ButtonAt(g,3,"起点   "+places[spot],233,641,195,53);
        ButtonAt(g,4,"光照   "+timeLabels[period],440,641,153,53);
        ButtonAt(g,5,"画面   "+presets[quality],605,641,155,53);
        ButtonAt(g,7,DisplaySize(sizeIndex),772,641,185,53);
        ButtonAt(g,6,"打开编辑器",1024,641,167,53);
        LabelAt(g,"© OpenStreetMap contributors · Overture · Q. Shi et al.  /  ODbL",54,718,12,muted);
        if(showOptions)DrawOptions(g);
    }
    protected override void OnPaint(PaintEventArgs e){
        base.OnPaint(e);
        e.Graphics.ScaleTransform(ClientSize.Width/W,ClientSize.Height/H);
        Compose(e.Graphics);
    }
    int Hit(Point at){
        var p=new PointF(W*at.X/ClientSize.Width,H*at.Y/ClientSize.Height);
        foreach(var rect in hitList)if(rect.Value.Contains(p))return rect.Key;
        return -1;
    }
    protected override void OnMouseMove(MouseEventArgs e){
        base.OnMouseMove(e);
        int k=Hit(e.Location);if(k==hover)return;hover=k;Cursor=k<0?Cursors.Default:Cursors.Hand;Invalidate();
    }
    protected override void OnMouseUp(MouseEventArgs e){
        base.OnMouseUp(e);if(e.Button==MouseButtons.Left)Act(Hit(e.Location));
    }
    protected override void OnKeyDown(KeyEventArgs e){
        if(showOptions){
            if(e.KeyCode==Keys.Escape)OptionsAction(352);
            if(e.KeyCode==Keys.Enter)OptionsAction(353);
            return;
        }
        if(e.KeyCode==Keys.G)Act(5);
        if(e.KeyCode==Keys.Enter)Act(2);
        if(e.KeyCode==Keys.Escape){if(showMap&&day!=null)Act(3);else Close();}
        if(e.KeyCode==Keys.T)Act(4);
        if(e.KeyCode==Keys.M)Act(3);
        base.OnKeyDown(e);
    }
    void Act(int k){
        if(showOptions){OptionsAction(k);return;}
        if(k==2||k==6){
            try{Start(k==6);Close();}
            catch(Exception ex){MessageBox.Show(ex.Message,Text);}
            return;
        }
        if(k==3&&day!=null){showMap=!showMap;closeViews=spot>=pageSize;}
        if(k==4)period=(period+1)%3;
        if(k==5||k==7){previous=Choices();showOptions=true;}
        if(k==8||k==9)closeViews=k==9;
        if(k>=100){spot=k%100;showMap=day==null;}
        Invalidate();
    }
    string Args(bool edit,bool standalone) {
        string tag=spot==0?"Gate":"Spot"+(spot+1).ToString("00");
        string map="/Game/GDUT/Campus"+levelSuffix[period];
        string head=standalone?"":"\""+Project+"\" ";
        return head+map+(edit?"":"#"+tag)+(standalone||edit?"":" -game")+
            " -NoSplash -NoP4 -NoSourceControl -NoScreenMessages -ZenDataPath=\""+Path.Combine(Cache,"Zen")+"\""+
            (edit?"":DisplayArgs());
    }
    void Start(bool edit) {
        string binary=Path.Combine(Root,@"Unreal\Build\Windows\GDUTWalk.exe");
        bool standalone=!edit&&File.Exists(binary);
        if(!standalone){
            binary=Editor;
            if(!File.Exists(Editor))throw new FileNotFoundException("未找到 UE 5.9 编辑器。");
            if(!File.Exists(Path.Combine(ProjectDir,@"Content\GDUT\Campus.umap")))throw new FileNotFoundException("校区关卡尚未生成。");
        }
        var cmd=new ProcessStartInfo(binary){UseShellExecute=false,WorkingDirectory=Path.GetDirectoryName(binary),Arguments=Args(edit,standalone)};
        foreach(var name0 in new[]{"DDC","Temp","Zen","CUDA"})Directory.CreateDirectory(Path.Combine(Cache,name0));
        cmd.EnvironmentVariables["UE-LocalDataCachePath"]=Path.Combine(Cache,"DDC");
        cmd.EnvironmentVariables["UE-ZenDataPath"]=Path.Combine(Cache,"Zen");
        cmd.EnvironmentVariables["TEMP"]=Path.Combine(Cache,"Temp");
        cmd.EnvironmentVariables["TMP"]=Path.Combine(Cache,"Temp");
        cmd.EnvironmentVariables["CUDA_CACHE_PATH"]=Path.Combine(Cache,"CUDA");
        using(var proc=Process.Start(cmd)){}
    }
    [STAThread] static void Main(string[] args){
        SetProcessDPIAware();
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        bool test=args.Length==2&&args[0]=="--render-menu";
        if(test)Root=Path.GetFullPath(args[1]);
        using(var form=new WalkLauncher()){
            if(test){
                using(var bmp=new Bitmap((int)W,(int)H))
                using(var g=Graphics.FromImage(bmp)){
                    form.Compose(g);
                    bmp.Save(Path.Combine(Root,@".work\launcher.png"),System.Drawing.Imaging.ImageFormat.Png);
                    int original=form.spot;
                    form.spot=2;form.period=1;
                    form.Compose(g);
                    bmp.Save(Path.Combine(Root,@".work\launcher-lake.png"),System.Drawing.Imaging.ImageFormat.Png);
                    form.spot=16;form.period=2;
                    form.Compose(g);
                    bmp.Save(Path.Combine(Root,@".work\launcher-night.png"),System.Drawing.Imaging.ImageFormat.Png);
                    form.spot=original;form.period=0;
                    form.showMap=true;form.Compose(g);
                    bmp.Save(Path.Combine(Root,@".work\launcher-map.png"),System.Drawing.Imaging.ImageFormat.Png);
                    if(form.places.Length>pageSize){
                        form.closeViews=true;
                        form.spot=pageSize;
                        form.Compose(g);
                        bmp.Save(Path.Combine(Root,@".work\launcher-close.png"),System.Drawing.Imaging.ImageFormat.Png);
                    }
                    form.CheckOptions(g,bmp);
                }
                return;
            }
            Application.Run(form);
        }
    }
}
