import java.io.*;
import java.util.*;
import java.lang.reflect.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import static java.nio.charset.StandardCharsets.UTF_8;

/** Android 11 Wi-Fi client for an Anland KDE session. */
public final class WifiBridge {
    static final String PKG="com.android.shell";
    static Class<?> cls(String n)throws Exception {return Class.forName(n);}
    static Object field(Object o,String k)throws Exception {return o.getClass().getField(k).get(o);}
    static Object call(Object o,String name)throws Exception {return o.getClass().getMethod(name).invoke(o);}
    final Class<?> api=cls("android.net.wifi.IWifiManager"), cfg=cls("android.net.wifi.WifiConfiguration"), ib=cls("android.os.IBinder");
    final Object wifi;
    final Method connect;
    WifiBridge()throws Exception {
        Object b=cls("android.os.ServiceManager").getMethod("getService",String.class).invoke(null,"wifi");
        wifi=cls("android.net.wifi.IWifiManager$Stub").getMethod("asInterface",ib).invoke(null,b);
        if(wifi==null) throw new IOException();
        connect=api.getMethod("connect",cfg,int.class,ib,cls("android.net.wifi.IActionListener"),int.class);
    }
    Object query(String name)throws Exception {
        return api.getMethod(name,String.class,String.class).invoke(wifi,PKG,null);
    }
    static String clean(String s){
        if(s==null||s.equals("<unknown ssid>")) return "";
        return s.length()>=2&&s.startsWith("\"")&&s.endsWith("\"")?s.substring(1,s.length()-1):s;
    }
    static final class Net {
        String name,sec;
        int signal,frequency,id=-1;
        Net(String ssid,String type,int db,int mhz){name=ssid;sec=type;signal=db;frequency=mhz;}
    }
    static String security(String flags){
        if(flags.contains("EAP")||flags.contains("WEP")||flags.contains("WAPI")||flags.contains("DPP")||flags.contains("SUITE_B"))return "other";
        if(flags.contains("SAE"))return flags.contains("PSK")?"mixed":"sae";
        if(flags.contains("PSK"))return "psk";
        if(flags.contains("OWE"))return "owe";
        if(flags.contains("RSN")||flags.contains("WPA")||flags.contains("OSEN")||!flags.contains("[ESS]"))return "other";
        return "open";
    }
    static String key(String ssid,String type){return type+":"+ssid;}
    Map<String,Net> networks()throws Exception {
        Map<String,Net> nets=new LinkedHashMap<>();
        for(Object s:(List<?>)query("getScanResults")){
            String ssid=(String)field(s,"SSID");
            if(ssid==null||ssid.isEmpty()||ssid.getBytes(UTF_8).length>32||ssid.indexOf('\0')>=0)continue;
            String sec=security((String)field(s,"capabilities"));
            int level=(int)field(s,"level"),freq=(int)field(s,"frequency");
            String k=key(ssid,sec);
            if(!nets.containsKey(k)||nets.get(k).signal<level)nets.put(k,new Net(ssid,sec,level,freq));
        }
        Object list=query("getConfiguredNetworks");
        if(list!=null)for(Object c:(List<?>)call(list,"getList")){
            String ssid=clean((String)field(c,"SSID"));
            BitSet km=(BitSet)field(c,"allowedKeyManagement");
            String sec=km.get(8)?"sae":km.get(1)||km.get(4)?"psk":km.get(9)?"owe":"other";
            if(sec.equals("other"))continue;
            Net n=nets.get(key(ssid,sec));
            if(n==null&&(sec.equals("psk")||sec.equals("sae")))n=nets.get(key(ssid,"mixed"));
            if(n!=null)n.id=(int)field(c,"networkId");
        }
        return nets;
    }
    String current()throws Exception {
        Object info=query("getConnectionInfo");
        return info==null||!"COMPLETED".equals(String.valueOf(call(info,"getSupplicantState")))?"":clean((String)call(info,"getSSID"));
    }
    int enabled()throws Exception {return (int)api.getMethod("getWifiEnabledState").invoke(wifi)==3?1:0;}
    boolean scan()throws Exception {return (boolean)query("startScan");}
    Object config(Net n,String password)throws Exception {
        if(n==null||n.sec.equals("other"))throw new IllegalArgumentException();
        if(n.id>=0&&password.isEmpty())return null;
        int type;
        switch(n.sec){
            case "open":type=0;break;
            case "owe":type=6;break;
            case "mixed":case "psk":type=2;break;
            case "sae":type=4;break;
            default:throw new IllegalArgumentException();
        }
        Object c=cfg.getConstructor().newInstance();
        cfg.getField("SSID").set(c,"\""+n.name+"\"");
        cfg.getMethod("setSecurityParams",int.class).invoke(c,type);
        if(type==2||type==4){
            if(!password.matches(type==2?"[ -~]{8,63}":"[ -~]{1,63}"))throw new IllegalArgumentException();
            cfg.getField("preSharedKey").set(c,"\""+password+"\"");
        }else if(!password.isEmpty())throw new IllegalArgumentException();
        return c;
    }
    void select(String name,String mode,String pass)throws Exception {
        Net n=networks().get(key(name,mode));
        if(n==null||name.equals(current())||enabled()!=1)throw new IllegalArgumentException();
        Object c=config(n,pass);
        connect.invoke(wifi,c,c==null?n.id:-1,cls("android.os.Binder").getConstructor().newInstance(),null,1);
    }
    static void put(DataOutputStream out,String s)throws IOException{
        byte[] b=s.getBytes(UTF_8);out.writeInt(b.length);out.write(b);
    }
    static String take(DataInputStream in,int max)throws IOException{
        int n=in.readInt();if(n<0||n>max)throw new IOException();
        byte[] b=new byte[n];in.readFully(b);return new String(b,UTF_8);
    }
    void session(InputStream input,OutputStream output)throws Exception{
        DataInputStream in=new DataInputStream(input);
        DataOutputStream out=new DataOutputStream(new BufferedOutputStream(output));
        for(;;){
            int op=in.read();
            if(op<0)return;
            if(op==1){
                int state=enabled();
                String ssid=state==1?current():"";
                Map<String,Net> nets=state==1?networks():Collections.emptyMap();
                out.writeInt(state);put(out,ssid);out.writeInt(nets.size());
                for(Net n:nets.values()){
                    put(out,n.name);put(out,n.sec);out.writeInt(n.signal);out.writeInt(n.frequency);out.writeInt(n.id);
                }
            }else if(op==2)out.writeInt(scan()?1:0);
            else if(op==3){
                String s=take(in,32),m=take(in,8),p=take(in,63);
                try{select(s,m,p);out.writeInt(1);}catch(Exception bad){out.writeInt(0);}
            }else if(op==4){
                out.writeInt(enabled());put(out,current());
            }else return;
            out.flush();
        }
    }
    static String path(String container,String runtime)throws Exception{
        Path pidFile=Paths.get("/data/local/Droidspaces/Pids",container+".pid");
        String pid=new String(Files.readAllBytes(pidFile),UTF_8).trim();
        if(!pid.matches("[1-9][0-9]{0,6}"))throw new IOException();
        return "/proc/"+pid+"/root"+runtime+"/mi9-wifi.sock";
    }
    void serve(String file,int uid)throws Exception{
        Class<?> addr=cls("android.net.LocalSocketAddress"),ns=cls("android.net.LocalSocketAddress$Namespace");
        Object a=addr.getConstructor(String.class,ns).newInstance(file,ns.getField("FILESYSTEM").get(null));
        Class<?> socket=cls("android.net.LocalSocket");
        Object s=socket.getConstructor().newInstance();
        try{
            socket.getMethod("connect",addr).invoke(s,a);
            if((int)call(call(s,"getPeerCredentials"),"getUid")!=uid)throw new SecurityException();
            session((InputStream)call(s,"getInputStream"),(OutputStream)call(s,"getOutputStream"));
        }finally{call(s,"close");}
    }
    public static void main(String[] args)throws Exception {
        if(args.length==1&&args[0].equals("test")){
            WifiBridge b=new WifiBridge();
            System.out.println("enabled="+b.enabled()+" connected="+!b.current().isEmpty());
            System.out.println("scan="+b.scan());
            Thread.sleep(3300);
            System.out.println("count="+b.networks().size());
            for(String s:new String[]{"open","psk","sae","owe","mixed"})
                b.config(new Net("Test",s,-55,2412),s.equals("open")||s.equals("owe")?"":"sampleonly");
            System.out.println("profiles OK; no connect sent");return;
        }
        if(args.length!=3 || !args[0].matches("[A-Za-z0-9][A-Za-z0-9_-]{0,31}")
                || args[1].length()>64 || !args[1].matches("/run(/[-A-Za-z0-9_]+){1,4}")
                || !args[2].matches("[1-9][0-9]{0,8}"))throw new IllegalArgumentException("Invalid bridge configuration");
        int uid=Integer.parseInt(args[2]);
        while(true){
            try{
                String file=path(args[0],args[1]);
                if(Files.exists(Paths.get(file))){
                    Path dir=Paths.get(file).getParent();
                    int owner=(int)Files.getAttribute(dir,"unix:uid",LinkOption.NOFOLLOW_LINKS);
                    int mode=(int)Files.getAttribute(dir,"unix:mode",LinkOption.NOFOLLOW_LINKS);
                    if(owner!=uid || (mode&0170777)!=0040700)throw new SecurityException();
                    new WifiBridge().serve(file,uid);
                }
            }
            catch(NoSuchFileException ignored){}
            catch(Exception e){System.err.println("WiFi "+e.getClass().getSimpleName());}
            Thread.sleep(3000);
        }
    }
}
