import java.nio.file.Path;
import java.nio.file.Files;
import java.util.*;
import java.io.IOException;

public final class Batch {
    public static Workshop simulate(Workshop.Config cfg,int seed,boolean details){
        Workshop w=new Workshop(cfg,Workshop.input(cfg,seed),details);
        w.advance(600);return w;
    }
    public static void run(Path dir)throws IOException{
        Files.createDirectories(dir);
        List<Workshop.Config> plans=new ArrayList<>();
        for(int l=1;l<=3;l++)for(int p:new int[]{3,5,7})for(int a:new int[]{4,6,8})
            plans.add(new Workshop.Config(l,p,3,a,false,false));
        for(int k=3;k<=6;k++)plans.add(Workshop.config(k));
        StringBuilder out=new StringBuilder("scenario,seed,"+Workshop.HEAD+"\n");
        for(var cfg:plans)for(int seed=1;seed<=20;seed++){
            Workshop w=simulate(cfg,seed,seed==1);
            out.append(cfg.key()+","+seed+","+w.summary());
            if(seed==1)w.export(dir.resolve(cfg.key()));
        }
        Files.writeString(dir.resolve("runs.csv"),out);
        StringBuilder breakdown=new StringBuilder("seed,down,up,interrupted_car,"+Workshop.HEAD+"\n");
        for(int seed=1;seed<=20;seed++){
            var base=Workshop.config(8);
            var f=new Workshop(base,Workshop.input(base,seed),seed==1);
            f.randomFailure(seed);f.advance(f.horizon);
            breakdown.append(Workshop.row(seed,f.failedAt,f.restoredAt,f.interrupted).strip()+","+f.summary());
            if(seed==1)f.export(dir.resolve(f.key()));
        }
        Files.writeString(dir.resolve("failures.csv"),breakdown);
        StringBuilder week=new StringBuilder("seed,priority,day,opening,arrivals,completed,refused,left,closing,parking,repair,lift1,lift2,parked_ids,in_service_ids\n");
        var cfg=Workshop.config(0);
        for(int seed=1;seed<=20;seed++)for(boolean priority:new boolean[]{true,false}){
            Workshop w=new Workshop(cfg,Workshop.days(cfg,seed,5),seed==1,5,priority);
            w.advance(w.horizon);
            for(String line:w.daily.toString().split("\n"))if(!line.startsWith("day"))week.append(seed+","+priority+","+line+"\n");
            if(seed==1)w.export(dir.resolve(priority?"Week":"Week_fifo"));
        }
        Files.writeString(dir.resolve("weeks.csv"),week);
    }
    public static void main(String[] args)throws Exception{
        run(Path.of(args.length>0?args[0]:"results_regenerated"));
    }
}
