// Offline local trial packer for cepheus RC1. No Android or network communication.
// Build with the .NET Framework compiler. The developer package includes build-windows.cmd.
using System;
using System.IO;
using System.Text;
using System.Windows.Forms;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Security.Cryptography;
using System.Globalization;
using System.Reflection;

[assembly: AssemblyTitle("Mi 9 Boot • cepheus RC1")]
[assembly: AssemblyDescription("Offline boot image preparation for MIUI RFACNXM")]
[assembly: AssemblyVersion("1.0.0.1")]

internal static class Mi9Boot {
    const int Page=4096, MaxImage=134217728;
    const string KernelPin="ce451a70034a4717581569419c9430b31f25157143658293a4f456e616906bf8";
    const string ReportPin="7bbeccf9dcb17be04b3d49fd369f3760b3378875f6031f37b76e5f103c63854a";
    const string StockPin="e806ed641f57df78c23fb6ee011df929098e92fa01b9208d6418dfd7bf3e7761";
    const string CmdPin="fdd2a14ee73565864c22ba424e68943b0ee0cf48b1cfff73067b9f510b31e33a";
    static readonly string Root=Path.GetFullPath(AppDomain.CurrentDomain.BaseDirectory);
    static void Check(bool ok,string msg) { if(!ok) throw new InvalidDataException(msg); }
    static string Hex(byte[] b) {return BitConverter.ToString(b).Replace("-","").ToLowerInvariant();}
    static string Hash(byte[] b) {using(SHA256 h=SHA256.Create()) return Hex(h.ComputeHash(b));}
    static int Align(int n) {return checked((n+Page-1)/Page*Page);}
    static int I32(byte[] b,int p){return BitConverter.ToInt32(b,p);}
    static byte[] Slice(byte[] b,int p,int n) {
        byte[] r=new byte[n]; Buffer.BlockCopy(b,p,r,0,n); return r;
    }
    static byte[] Read(string path,int limit) {
        FileInfo info=new FileInfo(path);
        Check(info.Exists && (info.Attributes & (FileAttributes.Directory|FileAttributes.ReparsePoint))==0,
            "找不到普通文件。请完整解压软件包，并选择本机 .img 文件。");
        using(FileStream f=File.Open(path,FileMode.Open,FileAccess.Read,FileShare.Read)) {
            Check(f.Length>0 && f.Length<=limit,"文件长度不匹配。请使用小米 9 的完整 boot 镜像。");
            using(BinaryReader br=new BinaryReader(f)) {
                byte[] data=br.ReadBytes((int)f.Length);
                Check(data.Length==f.Length,"读取不完整。"); return data;
            }
        }
    }
    static bool Zero(byte[] b,int start,int end) {
        for(int k=start;k<end;k++) if(b[k]!=0) return false;
        return true;
    }
    static void Change(byte[] b,string from,string to) {
        byte[] word=Encoding.ASCII.GetBytes(from+"\0");
        int hit=-1;
        for(int i=0;i<=b.Length-word.Length;i++) {
            if(b[i]!=word[0]) continue;
            int j=1;
            while(j<word.Length && b[i+j]==word[j]) ++j;
            if(j!=word.Length) continue;
            Check(hit<0,"内核启动参数不唯一。"); hit=i;
        }
        Check(hit>=20 && hit+word.Length<=20+I32(b,16),"缺少预期的 Magisk 启动参数。");
        Encoding.ASCII.GetBytes(to).CopyTo(b,hit);
    }
    static int CpioNumber(byte[] b,int p) {
        int n;
        Check(Int32.TryParse(Encoding.ASCII.GetString(b,p,8),NumberStyles.AllowHexSpecifier,
            CultureInfo.InvariantCulture,out n) && n>=0,"无效的 ramdisk 记录。");
        return n;
    }
    static void CheckRam(byte[] ram) {
        bool init=false,backup=false,end=false;
        for(int i=0;i<=ram.Length-110;) {
            Check(Encoding.ASCII.GetString(ram,i,6)=="070701","仅支持本机型参考版本的未压缩 Magisk ramdisk。");
            int size=CpioNumber(ram,i+54),len=CpioNumber(ram,i+94);
            Check(len>=1 && len<=4096 && i+110+len<=ram.Length && ram[i+109+len]==0,"无效的 ramdisk 文件名。");
            string name=Encoding.ASCII.GetString(ram,i+110,len-1);
            int pos=(i+110+len+3)&~3;
            Check(size<=ram.Length-pos,"ramdisk 数据不完整。");
            i=(pos+size+3)&~3;
            if(name=="TRAILER!!!") {end=true;break;}
            if(name=="init" && size>0) init=true;
            if(name==".backup/.magisk") backup=true;
        }
        Check(init && backup && end,"缺少 Magisk 标记或完整 init。请选择本人已验证的 Magisk 镜像。");
    }
    static byte[] Kernel() {
        byte[] k=Read(Path.Combine(Root,"dist","Image-dtb"),MaxImage);
        Check(Hash(k)==KernelPin && Hash(Read(Path.Combine(Root,"dist","build.json"),65536))==ReportPin,
            "预编译内核或清单已改变。请重新解压完整 RC1 普通版。");
        Change(k,"skip_initramfs","want_initramfs");return k;
    }
    static byte[] Make(string file) {
        byte[] k=Kernel();
        byte[] b=Read(file,MaxImage);
        Check(b.Length>=Page && Encoding.ASCII.GetString(b,0,8)=="ANDROID!" &&
              I32(b,12)==32768 && Zero(b,20,32) && I32(b,32)==256 && I32(b,36)==Page &&
              I32(b,40)==1 && I32(b,44)==369099098 && Zero(b,1632,1644) && I32(b,1644)==1648,
              "启动头不匹配。仅适用于小米 9 国行 V12.5.6.0.RFACNXM。");
        int n=I32(b,8), r=I32(b,16);
        Check(r>0,"这个 boot 没有 ramdisk。请提供已用 Magisk 修补的 boot。");
        Check(n==43981273 && r<=16*1024*1024,"请用本人同版本原厂 boot 经 Magisk 修补的镜像，不能用已换内核的 boot。");
        int off=Page+Align(n);
        Check(off+Align(r)<=b.Length && Zero(b,Page+n,off) && Zero(b,off+r,off+Align(r)),
              "文件被截断或页填充异常。");
        byte[] cmd=Slice(b,64,333);
        Check(Hash(cmd)==CmdPin && Zero(b,397,576) && Zero(b,608,1632),"MIUI 命令行与目标固件不同。");
        byte[] old=Slice(b,Page,n); Change(old,"want_initramfs","skip_initramfs");
        Check(Hash(old)==StockPin,"原始内核与小米 9 国行参考版本不一致。");
        byte[] ram=Slice(b,off,r); CheckRam(ram);
        byte[] id;
        // Legacy Android boot header v1 ID. No signing keys or boot-partition operations.
        using(SHA1 h=SHA1.Create()) {
            foreach(byte[] part in new byte[][]{k,ram,new byte[0],new byte[0]}) {
                if(part.Length!=0) h.TransformBlock(part,0,part.Length,null,0);
                h.TransformBlock(BitConverter.GetBytes(part.Length),0,4,null,0);
            }
            h.TransformFinalBlock(new byte[0],0,0); id=h.Hash;
        }
        byte[] output=new byte[Page+Align(k.Length)+Align(r)];
        Buffer.BlockCopy(b,0,output,0,48);
        BitConverter.GetBytes(k.Length).CopyTo(output,8);
        cmd.CopyTo(output,64);id.CopyTo(output,576);BitConverter.GetBytes(1648).CopyTo(output,1644);
        k.CopyTo(output,Page);ram.CopyTo(output,Page+Align(k.Length));
        return output;
    }
    static string Save(string folder,byte[] image) {
        string target=Path.GetFullPath(folder);
        Check(Directory.Exists(target) && !target.StartsWith(@"\\") &&
              !(target.TrimEnd('\\')+"\\").StartsWith(Root,StringComparison.OrdinalIgnoreCase),
              "请选择软件包以外的本机私有目录。");
        string dir=Path.Combine(target,"Mi9-Private-"+DateTime.Now.ToString("yyyyMMdd-HHmmss")+"-"+Guid.NewGuid().ToString("N").Substring(0,6));
        Directory.CreateDirectory(dir);
        string path=Path.Combine(dir,"trial.img");
        string sha=Hash(image);
        using(FileStream f=File.Open(path,FileMode.CreateNew,FileAccess.Write,FileShare.None)) {
            f.Write(image,0,image.Length); f.Flush(true);
        }
        Check(Hash(Read(path,MaxImage))==sha,"输出读回校验失败。请勿使用该文件。");
        using(StreamWriter w=new StreamWriter(File.Open(Path.Combine(dir,"SHA256SUMS"),FileMode.CreateNew,FileAccess.Write),Encoding.ASCII))
            w.Write(sha+"  trial.img\n");
        return path;
    }
    static Label Caption(string text,int x,int y,int width,int height,float size,bool bold,Color color) {
        Label l=new Label(); l.Text=text; l.SetBounds(x,y,width,height); l.ForeColor=color;
        l.Font=new Font("Microsoft YaHei UI",size,bold?FontStyle.Bold:FontStyle.Regular);
        return l;
    }
    static void Run() {
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        using(Form form=new Form()) {
            Color ink=Color.FromArgb(26,42,59), muted=Color.FromArgb(63,85,102),blue=Color.FromArgb(12,99,154);
            form.AutoScaleMode=AutoScaleMode.Dpi; form.AutoScaleDimensions=new SizeF(96,96);
            form.Font=new Font("Microsoft YaHei UI",10); form.Text="小米 9  ·  本地启动镜像工具";
            form.ClientSize=new Size(620,348);form.BackColor=Color.White;
            form.FormBorderStyle=FormBorderStyle.FixedDialog;form.MaximizeBox=false;
            form.StartPosition=FormStartPosition.CenterScreen;
            form.Controls.Add(Caption("CEPHEUS     /     MIUI 12.5.6.0.RFACNXM     /     RC1",32,25,560,24,10,true,blue));
            form.Controls.Add(Caption("生成小米 9 临时启动镜像",30,58,570,46,18,true,ink));
            form.Controls.Add(Caption("1    选择你的原厂 boot 经 Magisk 修补后得到的 .img 文件。\n2    选择一个本机私有目录，工具将新建子目录保存 trial.img。",32,119,560,63,11,false,muted));
            form.Controls.Add(Caption("仅在电脑上生成文件。不会连接手机或刷写分区。\nRC1 尚未真机验证。生成的镜像含你的个人数据，请勿分享。",32,189,560,58,10,false,muted));
            Button go=new Button(); go.SetBounds(32,266,210,48); go.Text="选择 Magisk 镜像…";
            go.BackColor=blue;go.ForeColor=Color.White;go.FlatStyle=FlatStyle.Flat;
            go.FlatAppearance.BorderSize=0;go.Cursor=Cursors.Hand;form.Controls.Add(go);
            Label status=Caption("4.14.190-perf-mi9ds",264,280,325,44,10,false,muted);
            form.Controls.Add(status);
            go.Click+=delegate {
                using(OpenFileDialog input=new OpenFileDialog())
                using(FolderBrowserDialog folder=new FolderBrowserDialog()) {
                    input.Filter="Android boot 镜像 (*.img)|*.img";input.Title="选择基于原厂内核的 Magisk boot";
                    if(input.ShowDialog(form)!=DialogResult.OK) return;
                    go.Enabled=false;
                    try {
                        status.Text="正在核对固件、内核和启动文件…";form.Refresh();
                        byte[] img=Make(input.FileName);
                        folder.Description="请选择软件包以外的私有目录。不要选公共或云同步目录。";
                        if(folder.ShowDialog(form)!=DialogResult.OK){status.Text="已取消，未写文件";return;}
                        string path=Save(folder.SelectedPath,img);
                        status.Text="已生成，读回校验通过";
                        MessageBox.Show(form,"已保存至\n"+path+"\n\n请保留原始备份。此文件只适用于本人设备。","生成完成",MessageBoxButtons.OK,MessageBoxIcon.Information);
                    } catch(Exception e) {
                        status.Text="未完成，请检查输入";
                        MessageBox.Show(form,e.Message,"生成失败",MessageBoxButtons.OK,MessageBoxIcon.Warning);
                    } finally { go.Enabled=true; }
                }
            };
            Application.Run(form);
        }
    }
    [STAThread] static int Main(string[] args) {
        try {
            if(args.Length==0) {Run();return 0;}
            if(args.Length==1 && args[0]=="--verify") {Kernel();Console.WriteLine("RC1 payload OK");return 0;}
            if(args.Length==2 && args[0]=="--check") {Console.WriteLine(Hash(Make(args[1])));return 0;}
            if(args.Length==3 && args[0]=="--create") {Console.WriteLine(Save(args[2],Make(args[1])));return 0;}
            return 2;
        } catch(Exception ex) { Console.Error.WriteLine(ex.Message);return 1; }
    }
}
