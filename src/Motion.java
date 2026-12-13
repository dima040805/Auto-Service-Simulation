/** A view of one ticket. Travel is schematic and never changes the event calendar. */
public final class Motion {
    public record Pose(double x,double y,double angle){}
    private final Workshop.Car c;
    private final int lifts;
    static final double ARC=Math.PI*129;
    static double limit(double x){return Math.max(0,Math.min(x,1));}
    public Motion(Workshop.Car c,int lifts){this.c=c;this.lifts=lifts;}
    private Pose loop(double d){
        if(d<=723)return new Pose(d,548,0);
        d-=723;
        if(d<ARC){
            double a=d/129;
            return new Pose(723+129*Math.sin(a),419+129*Math.cos(a),-a);
        }
        return new Pose(723-(d-ARC),290,Math.PI);
    }
    public Pose at(double t){
        double age=t-c.spec.arrival(),px=333+c.slot*58;
        if(c.slot<0)return loop(-35+Math.max(0,age)*820);
        int b=c.spec.lift()?c.bay:3+c.bay-lifts;
        double bx=228+113*b;
        if(c.exit>=0&&c.start>=0){
            double d=(t-c.exit)*530;
            if(d<=112)return new Pose(bx,178+d,Math.PI/2);
            return new Pose(bx-d+112,290,Math.PI);
        }
        double depart=c.start>=0?c.start:c.exit;
        if(depart<0){
            double d=limit(age/.96)*(px+125)-35;
            if(d<px-30)return loop(d);
            if(d<px+20){
                double a=(d-px+30)*Math.PI/100;
                return new Pose(px-30+30*Math.sin(a),518+30*Math.cos(a),-a);
            }
            return new Pose(px,518-(d-px-20),-Math.PI/2);
        }
        double d=(t-depart)*730;
        if(d<70)return new Pose(px,448+d,-Math.PI/2);
        if(d<120){
            double a=(d-70)*Math.PI/100;
            return new Pose(px+30-30*Math.cos(a),518+30*Math.sin(a),Math.PI/2-a);
        }
        double u=px+30+d-120;
        if(c.start<0)return loop(u);
        double v=u-(723+ARC+723-bx-30);
        if(v<0)return loop(u);
        if(v<50){
            double a=Math.PI*v/100;
            return new Pose(bx+30-30*Math.sin(a),260+30*Math.cos(a),Math.PI+a);
        }
        return new Pose(bx,Math.max(178,260-v+50),-Math.PI/2);
    }
    public boolean visible(double t){return t>=c.spec.arrival()&&(c.exit<0||t-c.exit<2.6)&&at(t).x()>=-32;}
    public static String label(Workshop.State s){
        return switch(s){
            case IN -> "въезд";case WAIT_DESK -> "очередь на приём";
            case DESK -> "оформление";case WAIT_MASTER -> "ожидание мастера";
            case INSPECT -> "осмотр";case PARTS -> "ожидание деталей";
            case READY -> "готов к работам";case LIFT -> "подъёмник";
            case FLOOR -> "пост без подъёмника";case DONE -> "выдача";
            case REFUSED -> "отказ";case LEFT -> "уход из очереди";
        };
    }
}
