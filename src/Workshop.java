import java.util.*;
import java.util.function.Consumer;
import java.nio.file.Path;
import java.nio.file.Files;
import java.nio.charset.StandardCharsets;
import java.io.IOException;

/** One terminating shift. The same transition rules are used by Main and by Batch. */
public final class Workshop {
    public static final double END = 600;
    public record Config(int lifts,int spaces,int crew,int mean,boolean original,boolean outage,boolean cover) {
        public Config(int l,int p,int m,int a,boolean old,boolean fail){
            this(l,p,m,a,old,fail,false);
        }
        public Config {
            if(lifts<1||lifts>3||spaces<1||spaces>7||crew<1||mean<4)
                throw new IllegalArgumentException("Invalid resources");
        }
        public String key(){
            return cover?"Relief":original?"Original":outage?"L1_pause":"L"+lifts+"_P"+spaces+"_M"+crew+"_A"+mean;
        }
    }
    public static Config config(int scenario){
        return switch(scenario){
            case 0,7,8 -> new Config(2,5,3,6,false,false);
            case 1 -> new Config(3,5,3,6,false,false);
            case 2 -> new Config(2,7,3,6,false,false);
            case 3 -> new Config(3,5,4,6,false,false);
            case 4 -> new Config(2,5,3,6,false,true);
            case 5 -> new Config(2,5,99,6,true,false);
            case 6 -> new Config(2,5,3,6,false,false,true);
            default -> throw new IllegalArgumentException("Unknown scenario");
        };
    }
    /** A service fixes the type of bay, the delivery route and the time law. */
    public enum Service {
        DIAGNOSTICS(false,false,7,23), ELECTRIC(false,true,7,23),
        CHASSIS(true,false,7,23), BRAKES(true,true,7,15), SUSPENSION(true,true,15,23);
        public final boolean lift,delivery;
        public final double min,max;
        Service(boolean l,boolean d,double lo,double hi){lift=l;delivery=d;min=lo;max=hi;}
        static Service pick(double category,double order,double subtype){
            if(category>=.7)return order<.5?ELECTRIC:DIAGNOSTICS;
            if(order>=.5)return CHASSIS;
            return subtype<.5?BRAKES:SUSPENSION;
        }
        double duration(double u){return min+(max-min)*u;}
    }
    public record Ticket(double arrival,Service service,double parts,double work,double choice,
                         double registration,double patience){
        public boolean lift(){return service.lift;}
        public String job(){return service.name();}
        // Fixed durations are used only for deterministic boundary tests.
        Ticket(double t,boolean lift,double parts,double work,double choice,double desk,double patience){
            this(t,Service.pick(lift?0:1,parts>0?0:1,0),parts,work,choice,desk,patience);
        }
    }
    public static List<Ticket> input(Config cfg,long seed){
        SplittableRandom root=new SplittableRandom(seed);
        var gaps=root.split();var lift=root.split();var need=root.split();var parts=root.split();
        var work=root.split();var choice=root.split();var desk=root.split();var patience=root.split();
        int a=cfg.mean()==4?3:4;
        List<Ticket> result=new ArrayList<>();
        for(double t=gaps.nextDouble(cfg.mean()-a,cfg.mean()+a);t<END;t+=gaps.nextDouble(cfg.mean()-a,cfg.mean()+a)){
            double delay=parts.nextDouble(5,15);
            // For a lift order with parts, the first bit selects the service,
            // the remaining bits form a uniform quantile within its own interval.
            double u=work.nextDouble();
            Service type=Service.pick(lift.nextDouble(),need.nextDouble(),u);
            double q=type.lift && type.delivery ? 2*u-Math.floor(2*u) : u;
            result.add(new Ticket(t,type,type.delivery?delay:0,type.duration(q),
                       choice.nextDouble(),desk.nextDouble(1,4),patience.nextDouble(5,12)));
        }
        return result;
    }
    /** Local working minutes only. The night has zero duration on this clock. */
    public static List<Ticket> days(Config cfg,long seed,int count){
        var stream=new ArrayList<Ticket>();
        for(int d=0;d<count;d++)
            for(Ticket t:input(cfg,seed+1000L*d))
                stream.add(new Ticket(t.arrival()+d*END,t.service(),t.parts(),t.work(),t.choice(),t.registration(),t.patience()));
        return stream;
    }
    public enum State {IN, WAIT_DESK, DESK, WAIT_MASTER, INSPECT, PARTS, READY, LIFT, FLOOR, DONE, REFUSED, LEFT}
    public static final class Car {
        public final int id;
        public final Ticket spec;
        public State state=State.IN;
        public int slot=-1,bay=-1,mechanic=-1;
        public double desk=-1,queue=-1,inspect=-1,ready=-1,start=-1,exit=-1;
        Car(int id,Ticket spec){this.id=id;this.spec=spec;}
        public boolean active(){return exit<0;}
    }
    public enum Kind {FINISH, BREAKDOWN, RESTORE, CHECKED, DELIVERED, REGISTERED, RESUME, TIMEOUT, ARRIVE}
    public record Event(double at,Kind kind,Car car) {}
    public record Move(double minute,Car car,State from,State to) {}
    public final Config cfg;
    public final ArrayList<Car> cars=new ArrayList<>();
    final PriorityQueue<Event> calendar=new PriorityQueue<>(Comparator.comparingDouble(Event::at)
        .thenComparing(Event::kind).thenComparingInt(e->e.car()==null?0:e.car().id));
    public Consumer<Move> observer;
    final Deque<Car> reception=new ArrayDeque<>(), inspection=new ArrayDeque<>();
    final ArrayList<Car> ready=new ArrayList<>();
    public final Car[] parking,posts,staff;
    public Car clerk,master;
    public int completed,refused,left,occupied,peak;
    public double now;
    private double adminBusy,masterBusy,parkingArea,repairArea,deskArea,masterArea;
    private final double[] busy,workload;
    private final boolean detailed;
    private final StringBuilder journal=new StringBuilder("minute,car,from_state,to_state,slot,bay,mechanic\n");
    private int transitions;
    public final double horizon;
    public final boolean overnightFirst;
    int a0,c0,r0,u0,carry,day;
    double busy0,busy1;
    public final StringBuilder daily=new StringBuilder("day,opening,arrivals,completed,refused,left,closing,parking,repair,lift1,lift2,parked_ids,in_service_ids\n");
    private String ids(Car[] array){
        var s=new StringJoiner("|");for(Car c:array)if(c!=null)s.add(""+c.id);return s.toString();
    }
    private void closeDay(){
        daily.append(row(++day,carry,cars.size()-a0,completed-c0,refused-r0,left-u0,remaining(),occupied,working(),
            (busy[0]-busy0)/6,cfg.lifts()>1?(busy[1]-busy1)/6:Double.NaN,ids(parking),ids(posts)));
        a0=cars.size();c0=completed;r0=refused;u0=left;carry=remaining();busy0=busy[0];if(cfg.lifts()>1)busy1=busy[1];
    }
    public Workshop(Config cfg,List<Ticket> stream,boolean detailed){this(cfg,stream,detailed,1,true);}
    public Workshop(Config cfg,List<Ticket> stream,boolean detailed,int days,boolean first){
        horizon=days*END;overnightFirst=first;
        this.cfg=cfg;this.detailed=detailed;
        parking=new Car[cfg.spaces()];posts=new Car[cfg.lifts()+(cfg.original()?99:2)];
        staff=new Car[cfg.crew()];busy=new double[posts.length];workload=new double[staff.length];
        int i=0;
        for(var t:stream)if(t.arrival()<horizon)schedule(t.arrival(),Kind.ARRIVE,new Car(++i,t));
        for(int d=0;d<days;d++){
            if(!cfg.original()){
                schedule(240+d*END,Kind.RESUME,null);
                schedule(260+d*END,Kind.RESUME,null);
            }
            schedule((d+1)*END,Kind.RESUME,null);
        }
        if(cfg.outage()){schedule(300,Kind.RESUME,null);schedule(360,Kind.RESUME,null);}
    }
    public double failedAt=-1,restoredAt=-1;
    public boolean broken;
    public int interrupted;
    public String key(){return failedAt>=0?"Lift_failure":cfg.key();}
    public void addFailure(double at,double duration){
        if(now!=0||failedAt>=0||at<=0||duration<=0||at+duration>=horizon||cfg.outage())
            throw new IllegalArgumentException("Invalid failure window");
        failedAt=at;restoredAt=at+duration;
        schedule(at,Kind.BREAKDOWN,null);schedule(restoredAt,Kind.RESTORE,null);
    }
    public void randomFailure(long seed){
        var rng=new SplittableRandom(seed ^ 0x53746F70L);
        addFailure(rng.nextDouble(120,480),rng.nextDouble(30,90));
    }
    private void stopFirstLift(){
        broken=true;
        Car car=posts[0];
        if(car==null)return;
        interrupted=car.id;
        Event finish=calendar.stream().filter(e->e.kind()==Kind.FINISH&&e.car()==car).findFirst().orElseThrow();
        calendar.remove(finish);
        schedule(finish.at()+(restoredAt-failedAt),Kind.FINISH,car);
    }
    public double next(){return calendar.isEmpty()?horizon:Math.min(horizon,calendar.peek().at());}
    public Kind kind(){return calendar.isEmpty()||calendar.peek().at()>horizon?Kind.RESUME:calendar.peek().kind();}
    private void schedule(double t,Kind k,Car c){calendar.add(new Event(t,k,c));}
    private void change(Car c,State s){
        State old=c.state;c.state=s;transitions++;
        if(detailed)journal.append(row(now,c.id,old,s,c.slot+1,c.bay+1,c.mechanic+1));
        if(observer!=null)observer.accept(new Move(now,c,old,s));
    }
    private void integrate(double t){
        double dt=t-now;
        if(dt<0)throw new IllegalStateException("Clock regression");
        if(clerk!=null)adminBusy+=dt;
        if(master!=null)masterBusy+=dt;
        for(int i=0;i<staff.length;i++)if(staff[i]!=null)workload[i]+=dt;
        for(int i=0;i<posts.length;i++)if(posts[i]!=null && !(i==0 && broken))busy[i]+=dt;
        parkingArea+=dt*occupied;repairArea+=dt*ready.size();
        deskArea+=dt*reception.size();masterArea+=dt*inspection.size();now=t;
    }
    // Complete work, assign available resources, then handle deadlines and new arrivals.
    public void advance(double until){
        if(until>horizon||until<now)throw new IllegalArgumentException("Invalid clock");
        while(!calendar.isEmpty()&&calendar.peek().at()<=until){
            integrate(calendar.peek().at());
            while(same()&&kind().ordinal()<Kind.TIMEOUT.ordinal()){
                Event e=calendar.remove();Car c=e.car();
                switch(e.kind()){
                    case FINISH -> {posts[c.bay]=null;staff[c.mechanic]=null;c.exit=now;completed++;change(c,State.DONE);}
                    case BREAKDOWN -> stopFirstLift();
                    case RESTORE -> broken=false;
                    case CHECKED -> {
                        master=null;
                        if(c.spec.parts()>0){change(c,State.PARTS);schedule(now+c.spec.parts(),Kind.DELIVERED,c);}
                        else enqueue(c);
                    }
                    case DELIVERED -> enqueue(c);
                    case REGISTERED -> {clerk=null;joinMaster(c);}
                    case RESUME -> {}
                    default -> throw new AssertionError();
                }
            }
            if(now==(day+1)*END)closeDay();
            if(now==horizon){calendar.clear();break;}
            dispatch();
            while(same()&&kind()==Kind.TIMEOUT){
                Car c=calendar.remove().car();
                if(inspection.remove(c)){free(c);left++;c.exit=now;change(c,State.LEFT);}
            }
            while(same()&&kind()==Kind.ARRIVE){
                Car c=calendar.remove().car();cars.add(c);
                if(occupied==parking.length){refused++;c.exit=now;change(c,State.REFUSED);}
                else{
                    c.slot=empty(parking);parking[c.slot]=c;occupied++;peak=Math.max(peak,occupied);
                    if(cfg.original())joinMaster(c);
                    else{reception.add(c);change(c,State.WAIT_DESK);}
                }
            }
            dispatch();check();
        }
        integrate(until);check();
    }
    private boolean same(){return !calendar.isEmpty()&&calendar.peek().at()==now;}
    private static int empty(Car[] a){for(int i=0;i<a.length;i++)if(a[i]==null)return i;return -1;}
    private void joinMaster(Car c){
        c.queue=now;inspection.add(c);change(c,State.WAIT_MASTER);
        if(!cfg.original())schedule(now+c.spec.patience(),Kind.TIMEOUT,c);
    }
    private void enqueue(Car c){c.ready=now;ready.add(c);change(c,State.READY);}
    private void free(Car c){if(parking[c.slot]!=c)throw new AssertionError();parking[c.slot]=null;occupied--;}
    public boolean pause(){return !cfg.original()&&!cfg.cover()&&now%END>=240&&now%END<260;}
    public boolean blocked(){return broken||cfg.outage()&&now>=300&&now<360;}
    private int select(Car car){
        int n=cfg.lifts();
        if(!car.spec.lift()){
            for(int i=n;i<posts.length;i++)if(posts[i]==null)return i;
            return -1;
        }
        int count=0;
        for(int i=0;i<n;i++)if(posts[i]==null&&(i!=0||!blocked()))count++;
        if(count==0)return -1;
        int target=(int)(car.spec.choice()*count);
        for(int i=0;i<n;i++)if(posts[i]==null&&(i!=0||!blocked())&&target--==0)return i;
        throw new AssertionError();
    }
    private void dispatch(){
        if(clerk==null&&!reception.isEmpty()){
            clerk=reception.remove();clerk.desk=now;change(clerk,State.DESK);
            schedule(now+clerk.spec.registration(),Kind.REGISTERED,clerk);
        }
        if(master==null&&!pause()&&!inspection.isEmpty()){
            master=inspection.remove();master.inspect=now;change(master,State.INSPECT);
            schedule(now+2,Kind.CHECKED,master);
        }
        // Overnight priority applies only among ready tickets compatible with a free bay.
        ready.sort(Comparator.comparingInt((Car c)->overnightFirst?(int)(c.spec.arrival()/END):0)
                    .thenComparingDouble(c->c.ready).thenComparingDouble(c->c.spec.arrival()).thenComparingInt(c->c.id));
        for(Iterator<Car> it=ready.iterator();it.hasNext();){
            int worker=empty(staff);if(worker<0)break;
            Car c=it.next();int bay=select(c);if(bay<0)continue;
            it.remove();free(c);c.bay=bay;c.mechanic=worker;
            posts[bay]=staff[worker]=c;c.start=now;
            change(c,c.spec.lift()?State.LIFT:State.FLOOR);
            schedule(now+c.spec.work(),Kind.FINISH,c);
        }
    }
    public int remaining(){return cars.size()-completed-refused-left;}
    public int working(){int n=0;for(Car c:staff)if(c!=null)n++;return n;}
    public void check(){
        int p=0,r=0;
        for(Car c:parking)if(c!=null){p++;if(c.start>=0||!c.active())throw new AssertionError();}
        for(Car c:posts)if(c!=null){r++;if(staff[c.mechanic]!=c||!c.active())throw new AssertionError();}
        if(p!=occupied||p+r!=remaining()||r!=working())throw new AssertionError("Resource balance");
    }
    public double load(int i){return now==0?0:100*busy[i]/now;}
    public double adminLoad(){return now==0?0:100*adminBusy/now;}
    public double masterLoad(){return now==0?0:100*masterBusy/now;}
    public double crewLoad(){return now==0?0:100*Arrays.stream(workload).sum()/(now*staff.length);}
    public static double div(double v,int n){return n>0?v/n:Double.NaN;}
    public static final String HEAD="arrived,completed,refused,left,unfinished,loss_pct,admin_pct,master_pct,crew_pct,parking_pct,lift1,lift2,lift3,lifts_pct,wait_desk,wait_master,wait_lift,wait_post,visit,peak,mean_desk_q,mean_master_q,mean_post_q,transitions,floor_pct";
    public double[] metrics(){
        double d=0,m=0,l=0,b=0,v=0;int nd=0,nm=0,nl=0,nb=0;
        for(Car c:cars){
            if(c.desk>=0){nd++;d+=c.desk-c.spec.arrival();}
            if(c.inspect>=0){nm++;m+=c.inspect-c.queue;}
            if(c.start>=0){nb++;b+=c.start-c.ready;if(c.spec.lift()){nl++;l+=c.start-c.ready;}}
            if(c.state==State.DONE)v+=c.exit-c.spec.arrival();
        }
        double na=Double.NaN;int n=cfg.lifts();
        return new double[]{cars.size(),completed,refused,left,remaining(),div(100.*(refused+left),cars.size()),
            cfg.original()?na:adminLoad(),masterLoad(),cfg.original()?na:crewLoad(),100*parkingArea/now/parking.length,
            load(0),n>=2?load(1):na,n==3?load(2):na,100*Arrays.stream(busy,0,n).sum()/now/n,
            div(d,nd),div(m,nm),div(l,nl),div(b,nb),div(v,completed),peak,deskArea/now,masterArea/now,repairArea/now,
            transitions,cfg.original()?na:(load(n)+load(n+1))/2};
    }
    public static String row(Object... args){
        StringJoiner j=new StringJoiner(",","","\n");
        for(Object a:args)j.add(a instanceof Double x?!Double.isFinite(x)?"":String.format(Locale.ROOT,"%.9f",x):String.valueOf(a));
        return j.toString();
    }
    public String summary(){return row((Object[])Arrays.stream(metrics()).boxed().toArray());}
    public void export(Path dir)throws IOException{
        Files.createDirectories(dir);
        Files.writeString(dir.resolve("summary.csv"),HEAD+"\n"+summary());
        Files.writeString(dir.resolve("events.csv"),journal);
        if(failedAt>=0)Files.writeString(dir.resolve("downtime.csv"),"down,up,interrupted_car\n"+row(failedAt,restoredAt,interrupted));
        if(horizon>END)Files.writeString(dir.resolve("days.csv"),daily);
        StringBuilder rows=new StringBuilder("id,arrival,lift,parts,work,registration,patience,choice,job,desk,queue,inspect,ready,start,exit,state,slot,bay,mechanic\n");
        for(Car c:cars){
            Ticket t=c.spec;
            rows.append(row(c.id,t.arrival(),t.lift(),t.parts(),t.work(),t.registration(),t.patience(),t.choice(),t.job(),
                c.desk,c.queue,c.inspect,c.ready,c.start,c.exit,c.state,c.slot+1,c.bay+1,c.mechanic+1));
        }
        Files.writeString(dir.resolve("cars.csv"),rows);
    }
}
