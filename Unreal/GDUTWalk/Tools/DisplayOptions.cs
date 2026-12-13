using System;
using System.Collections.Generic;
using System.Drawing;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Windows.Forms;
using System.Web.Script.Serialization;

// Display resolution and internal rendering resolution are independent. All
// options are checked numeric indices. No user string becomes a console command.
sealed partial class WalkLauncher {
    [DllImport("user32.dll")]
    static extern bool SetProcessDPIAware();
    const int pageSize=20;
    bool closeViews, showOptions;
    int quality=1, sizeIndex, scaleIndex, frameIndex, windowMode;
    readonly string[] presets={"流畅","均衡","高清","极致","摄影"};
    readonly int[] baseScale={67,85,88,100,125};
    readonly int[] scales={0,58,67,77,88,100,125,150};
    readonly int[] caps={0,30,45,60,90,120};
    readonly List<Size> sizes=new List<Size>();
    readonly string[] frames={"不限","30","45","60","90","120"};
    int[] previous;
    string DisplayPath {get {return Path.Combine(Cache,"Display.json");}}
    int RenderScale {get {return scaleIndex==0?baseScale[quality]:scales[scaleIndex];}}
    string DisplaySize(int index){
        return sizes[index].Width+" × "+sizes[index].Height;
    }
    int[] Choices(){return new[]{quality,sizeIndex,scaleIndex,frameIndex,windowMode};}
    void Restore(int[] values){
        if(values==null||values.Length!=5)return;
        int[] counts={presets.Length,sizes.Count,scales.Length,caps.Length,2};
        for(int i=0;i<counts.Length;i++)if(values[i]<0||values[i]>=counts[i])return;
        quality=values[0];sizeIndex=values[1];scaleIndex=values[2];frameIndex=values[3];windowMode=values[4];
    }
    void LoadDisplay(){
        var native=Screen.PrimaryScreen.Bounds.Size;
        sizes.Add(native);
        foreach(int h in new[]{1440,1080,900,720,540}){
            if(h>=native.Height)continue;
            int w=2*(int)Math.Round((double)native.Width*h/(native.Height*2));
            if(w>=800&&w<=native.Width)sizes.Add(new Size(w,h));
        }
        if(!File.Exists(DisplayPath))return;
        try {
            var d=new JavaScriptSerializer().Deserialize<Dictionary<string,int>>(File.ReadAllText(DisplayPath));
            int w=d["width"],h=d["height"];
            int size=sizes.FindIndex(v=>v.Width==w&&v.Height==h);
            Restore(new[]{d["quality"],Math.Max(0,size),d["scale"],d["cap"],d["windowed"]});
        } catch(ArgumentException){} catch(InvalidOperationException){}
          catch(KeyNotFoundException){} catch(IOException){} catch(UnauthorizedAccessException){}
    }
    void SaveDisplay(){
        var options=new {quality=quality,width=sizes[sizeIndex].Width,height=sizes[sizeIndex].Height,
                         scale=scaleIndex,cap=frameIndex,windowed=windowMode};
        Directory.CreateDirectory(Cache);
        File.WriteAllText(DisplayPath,new JavaScriptSerializer().Serialize(options),Encoding.UTF8);
    }
    string DisplayArgs(){
        Size size=sizes[sizeIndex];
        int q=quality;
        int[] levels={1,2,3,3,4};
        // An extra large history is expensive at native 1440p. Retain
        // a larger history in the photography profile within the memory limit.
        int[] histories={100,100,110,100,200};
        int[] pool={900,1400,1700,2048,2400};
        string[] bias={"0.5","-0.5","-0.75","-0.85","-1.5"};
        string[] error={"2.2","1.5","1.15","0.85","0.55"};
        string[] density={"0.65","0.88","1","1.18","1.35"};
        string[] sharpness={"0.31","0.35","0.32","0.27","0.20"};
        int pixels=size.Width*size.Height;
        int history=pixels>6000000?Math.Min(histories[q],125):histories[q];
        string cfg=String.Join(",",new[]{
            "sg.AntiAliasingQuality "+(q==0?2:q==4?4:3),
            "sg.ShadowQuality "+levels[q],
            "sg.GlobalIlluminationQuality "+levels[q],
            "sg.ReflectionQuality "+levels[q],
            "sg.EffectsQuality "+levels[q],
            "sg.PostProcessQuality "+levels[q],
            "sg.TextureQuality "+(q==0?1:q==1?2:3),
            "sg.ViewDistanceQuality "+(q==0?1:q==1?2:3),
            "r.ScreenPercentage "+RenderScale,
            "r.TSR.History.ScreenPercentage "+history,
            "r.AntiAliasingMethod 4",
            "r.Nanite.MaxPixelsPerEdge "+error[q],
            "r.Shadow.Virtual.ResolutionLodBiasDirectional "+bias[q],
            "r.Lumen.Reflections.DownsampleFactor "+(q<4?2:1),
            "r.Lumen.ScreenProbeGather.DownsampleFactor "+new[]{32,32,24,24,16}[q],
            "r.VolumetricCloud.ShadowMap.MaxResolution "+new[]{128,160,192,192,2048}[q],
            "r.VolumetricCloud.ShadowMap.RaySampleMaxCount "+new[]{8,10,12,12,128}[q],
            "r.VolumetricFog.GridPixelSize "+new[]{18,16,16,16,8}[q],
            "r.VolumetricFog.GridSizeZ "+new[]{48,64,72,80,128}[q],
            "r.Shadow.Virtual.SMRT.RayCountDirectional "+new[]{3,4,4,5,12}[q],
            "r.Shadow.Virtual.SMRT.SamplesPerRayDirectional "+new[]{3,3,4,4,8}[q],
            "r.MaxAnisotropy "+(q==0?8:16),
            "r.Streaming.PoolSize "+pool[q],
            "r.ViewDistanceScale "+density[q],
            "r.MotionBlurQuality 0","r.Tonemapper.Sharpen "+sharpness[q],
            "r.VSync 0","t.MaxFPS "+caps[frameIndex]});
        if(q<4){
            // World.py uses 1.8x final gather quality. UE 5.9 rounds the
            // octahedral tracing resolution up to a power of two. Use an 8x8
            // probe on this map, leaving the cinematic budget untouched.
            cfg+=",r.VolumetricCloud.ViewRaySampleMaxCount "+new[]{24,32,36,40}[q];
            if(q>0){
                // Keep UE's default cloud history. Its experimental temporal
                // path can lose the render target as the camera moves.
                cfg+=",r.Lumen.ScreenProbeGather.TracingOctahedronResolution 6"+
                     ",r.Lumen.Reflections.RadianceCache 1";
            }
            if(q>=2){
                // Share cached lighting on rough reflections. Smooth surfaces
                // still get dedicated rays. Use async compute where supported.
                cfg+=",r.Lumen.ScreenProbeGather.ShortRangeAO.DownsampleFactor 2"+
                     ",r.Lumen.ScreenProbeGather.ShortRangeAO.HorizonSearch.HZB 1"+
                     ",r.Lumen.ScreenProbeGather.RadianceCache.ProbeResolution 16"+
                     ",r.Lumen.ScreenProbeGather.RadianceCache.NumProbesToTraceBudget "+(q==2?112:128)+
                     ",r.Lumen.Reflections.AsyncCompute 1";
            }
            // Keep the more expensive SMRT penumbra for native and photo.
            if(q==1||q==2)cfg+=",r.Shadow.Virtual.ProjectionMethodDirectional 1"+
                              ",r.Shadow.Virtual.PCSS.SampleCountDirectional "+(q==1?16:24);
        }
        return " -ResX="+size.Width+" -ResY="+size.Height+(windowMode==1?" -windowed":" -fullscreen")+
               " -ExecCmds=\""+cfg+"\"";
    }
    void ChooseRow(Graphics g,int id,string label,float y,string[] values,int selected){
        LabelAt(g,label,196,y+23,18,muted,true);
        float width=720f/values.Length;
        for(int i=0;i<values.Length;i++)
            ButtonAt(g,id+i,values[i],346+i*width,y,width-8,46,selected==i);
    }
    void DrawOptions(Graphics g){
        hitList.Clear();
        using(var shade=new SolidBrush(Color.FromArgb(178,4,15,18)))g.FillRectangle(shade,0,0,W,H);
        Tile(g,new RectangleF(150,63,950,610),Color.FromArgb(247,12,33,37),18);
        Tile(g,new RectangleF(196,108,5,28),gold,2);
        LabelAt(g,"画面设置",218,121,27,pale,true);
        LabelAt(g,"Unreal Engine 5",892,122,17,muted);
        var resolution=sizes.ConvertAll(s=>s.Width+"×"+s.Height).ToArray();
        ChooseRow(g,300,"画质",169,presets,quality);
        ChooseRow(g,310,"输出分辨率",242,resolution,sizeIndex);
        var fractions=Array.ConvertAll(scales,s=>s==0?"自动":s+"%");
        ChooseRow(g,320,"渲染比例",315,fractions,scaleIndex);
        ChooseRow(g,330,"帧率上限",388,frames,frameIndex);
        ChooseRow(g,340,"显示模式",461,new[]{"全屏","窗口"},windowMode);
        var pixels=sizes[sizeIndex];
        string info="内部渲染约 "+Math.Round(pixels.Width*RenderScale/100.0)+" × "+Math.Round(pixels.Height*RenderScale/100.0);
        LabelAt(g,info+"　/　TSR "+RenderScale+"%",196,547,16,muted);
        if(RenderScale>100)LabelAt(g,"超采样会增加显存占用",807,547,15,gold);
        ButtonAt(g,351,"还原默认",196,591,141,47);
        ButtonAt(g,352,"取消",756,591,137,47);
        ButtonAt(g,353,"保存",906,591,152,47,true);
    }
    void OptionsAction(int id){
        if(id>=300&&id<300+presets.Length)quality=id-300;
        if(id>=310&&id<310+sizes.Count)sizeIndex=id-310;
        if(id>=320&&id<320+scales.Length)scaleIndex=id-320;
        if(id>=330&&id<330+caps.Length)frameIndex=id-330;
        if(id>=340&&id<342)windowMode=id-340;
        if(id==351)Restore(new[]{1,0,0,0,0});
        if(id==352){Restore(previous);showOptions=false;}
        if(id==353){
            try{SaveDisplay();showOptions=false;}
            catch(Exception ex){MessageBox.Show(ex.Message,Text);}
        }
        Invalidate();
    }
    void CheckOptions(Graphics g,Bitmap bmp){
        var original=Choices();
        var outputs=new List<object>();
        for(int i=0;i<presets.Length;i++){
            Restore(new[]{i,0,0,0,0});
            string line=Args(false,true);
            if(!line.Contains("r.ScreenPercentage "+baseScale[i]+",")||line.Contains("-NoTextureStreaming")||
               line.Contains("ShadowMap.TemporalFiltering.NewFrameWeight"))
                throw new InvalidOperationException("Invalid graphics profile "+i);
            if(i==3&&(!line.Contains("r.ScreenPercentage 100,")||
                      !line.Contains("r.Nanite.MaxPixelsPerEdge 0.85,")||
                      !line.Contains("sg.GlobalIlluminationQuality 3,")||
                      !line.Contains("r.ViewDistanceScale 1.18,")))
                throw new InvalidOperationException("Invalid native preset");
            if(i==4&&(line.Contains("r.Lumen.ScreenProbeGather.TracingOctahedronResolution ")||
                      line.Contains("r.Shadow.Virtual.ProjectionMethodDirectional ")||
                      !line.Contains("r.Lumen.Reflections.DownsampleFactor 1,")))
                throw new InvalidOperationException("Cinematic profile overridden");
            outputs.Add(new {name=presets[i],arguments=line});
        }
        Restore(new[]{2,sizes.Count-1,5,3,1});
        if(!DisplayArgs().Contains("-windowed")||!DisplayArgs().Contains("r.ScreenPercentage 100,")||
           !DisplayArgs().Contains("t.MaxFPS 60")||!DisplayArgs().Contains("-ResY="+sizes[sizeIndex].Height+" "))
            throw new InvalidOperationException("Manual display setting ignored.");
        for(int i=0;i<places.Length;i++){
            spot=i;
            var tag=i==0?"Gate":"Spot"+(i+1).ToString("00");
            if(!Args(false,true).Contains("#"+tag+" "))throw new InvalidOperationException(tag);
        }
        spot=0;Restore(original);showOptions=true;showMap=false;
        Compose(g);
        bmp.Save(Path.Combine(Root,@".work\launcher-settings.png"),System.Drawing.Imaging.ImageFormat.Png);
        showOptions=false;
        File.WriteAllText(Path.Combine(Root,@".work\profiles.json"),new JavaScriptSerializer().Serialize(outputs));
    }
}
