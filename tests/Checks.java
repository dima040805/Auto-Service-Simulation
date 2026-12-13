import java.util.*;
public class Checks {
    static Workshop.Ticket t(double at,boolean lift,double delivery,double work){
        return new Workshop.Ticket(at,lift,delivery,work,.1,1,6);
    }
    static void test(boolean b,String msg){if(!b)throw new AssertionError(msg);System.out.println("PASS "+msg);}
    static Workshop run(int s,Workshop.Ticket... input){
        var w=new Workshop(Workshop.config(s),List.of(input),true);w.advance(600);return w;
    }
    static Workshop runFailure(double minute){
        Workshop w=new Workshop(Workshop.config(8),List.of(t(1,true,0,10)),true);
        w.addFailure(minute,30);w.advance(600);return w;
    }
    public static void main(String[] args){
        test(run(0).remaining()==0&&run(0).metrics()[0]==0,"empty shift");
        var a=t(1,true,10,7);var b=t(2,true,10,7);
        var w=run(0,a,b);
        test(w.cars.get(0).start==14&&w.cars.get(1).start==16,"parallel supply, inspector FIFO");
        test(w.load(0)==700./600&&w.load(1)==700./600,"busy intervals");
        test(run(0,t(590,true,0,7),t(600,false,0,7)).completed==1,"finish at 600, closed to arrivals");
        w=run(0,t(594,true,0,10),t(597,false,0,7));
        test(w.completed==0&&w.remaining()==2&&w.load(0)==.5&&w.cars.get(1).start<0,"truncation, no start at 600");
        w=run(0,t(241,true,0,7),t(253,true,0,7));
        test(w.left==1&&w.completed==1&&w.cars.get(1).inspect==260,"patience, inspector wins tie");
        test(run(6,t(241,true,0,7)).left==0,"relief coverage");
        w=run(4,t(296,true,0,15),t(300,true,0,10),t(305,true,0,7));
        test(w.cars.get(0).exit==314&&w.cars.get(2).start==313,"outage: finish running job, no new starts on L1");
        w=run(0,a,a,a,a,a,a);
        test(w.refused==1&&w.peak==5&&w.cars.get(1).desk==2,"finite parking, desk FIFO");
        var x=new Workshop(new Workshop.Config(1,1,1,6,false,false),List.of(a,t(14,true,0,7)),true);
        x.advance(600);test(x.completed==2,"release before admission");
        var y=run(0,t(1,false,0,23),t(2,false,0,23),t(3,false,0,10),t(4,true,0,10));
        test(y.cars.get(2).start==27&&y.cars.get(3).start==10,"compatible post bypass");
        for(int s=0;s<=6;s++)for(int k=1;k<=20;k++){
            var cfg=Workshop.config(s);var z=new Workshop(cfg,Workshop.input(cfg,k),true);
            for(int i=1;i<=600;i++)z.advance(i);
            if(!z.summary().equals(Batch.simulate(cfg,k,false).summary()))throw new AssertionError();
        }
        // Both lift jobs can start at 610. Yesterday's car receives parts at 606.
        var last=List.of(t(584,true,0,23),t(590,true,13,7),t(601,true,0,7));
        for(boolean priority:new boolean[]{true,false}){
            var v=new Workshop(new Workshop.Config(1,5,3,6,false,false),last,true,2,priority);
            v.advance(600);test(v.remaining()==2&&v.occupied==1&&v.working()==1,"night preserves jobs");
            v.advance(1200);test(v.cars.get(priority?1:2).start==610&&v.completed==3,"morning priority="+priority);
        }
        var skip=new Workshop(new Workshop.Config(1,5,3,6,false,false),last.subList(1,3),true,2,true);
        skip.advance(1200);test(skip.cars.get(1).start==604,"parts pending do not block service");
        var fail=runFailure(5);
        test(fail.interrupted==1&&fail.cars.get(0).exit==44&&Math.abs(fail.load(0)-10./6)<1e-8,"interrupted repair resumes, downtime excluded");
        var idle=runFailure(14);
        test(idle.interrupted==0&&idle.cars.get(0).exit==14,"completion at failure instant precedes stop");
        for(int seed=1;seed<=20;seed++){
            for(var ticket:Workshop.input(Workshop.config(0),seed)){
                var type=ticket.service();
                if(ticket.lift()!=type.lift||type.delivery!=(ticket.parts()>0)||ticket.work()<type.min||ticket.work()>=type.max)throw new AssertionError();
            }
        }
        test(true,"service determines delivery, lift and duration");
        test(true,"140 stepped vs terminating runs");
    }
}
