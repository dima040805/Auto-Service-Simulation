import java.util.*;
// Sample the same Java paths as the AnyLogic vehicles, at two working minutes per second.
public class Replay {
  public static void main(String[] args) {
    var cfg=Workshop.config(0);
    Workshop w=new Workshop(cfg,Workshop.days(cfg,1,5),false,5,true);
    var recent=new ArrayDeque<String>();
    w.observer=m->{
      recent.addFirst(String.format(Locale.forLanguageTag("ru"),"%6.2f   № %-3d   %s → %s",m.minute(),m.car().id,Motion.label(m.from()),Motion.label(m.to())));
      if(recent.size()>3)recent.removeLast();
    };
    for(int[] part:new int[][]{{158,187},{238,264},{548,565},{593,634}})
      for(int j=part[0]*12;j<part[1]*12;j++){
        double t=j/12.; w.advance(t);
        StringJoiner line=new StringJoiner("|");
        line.add(""+t).add(""+w.cars.size()).add(""+w.completed).add(""+w.refused).add(""+w.left).add(""+w.remaining())
            .add(w.clerk==null?"свободен":"№ "+w.clerk.id).add(w.master==null?w.pause()?"перерыв":"свободен":"№ "+w.master.id)
            .add(w.working()+" / 3").add(w.occupied+" / 5");
        for(double v:new double[]{w.load(0),w.load(1),-1,w.crewLoad(),w.adminLoad(),w.masterLoad()})
            line.add(v<0?"резерв":String.format(Locale.forLanguageTag("ru"),"%.1f %%",v));
        for(String h:recent)line.add(h);
        for(Workshop.Car c:w.cars){
          var path=new Motion(c,2);if(!path.visible(t))continue;
          var p=path.at(t);
          line.add(c.id+","+Math.round(p.x())+","+Math.round(p.y())+","+Math.round(Math.toDegrees(p.angle()))+","+Motion.label(c.state));
        }
        System.out.println(line);
      }
  }
}
