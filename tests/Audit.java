public class Audit {
 public static void main(String[] args) {
  int walk=0,pause=0,admin=0,shift=0,old=0,early=0,late=0,order=0;
  double saved=0;
  for(int s=1;s<=20;s++){
   var c=Workshop.config(0);
   var x=Batch.simulate(c,s,false);
   for (var a:x.cars) {
    if(a.state==Workshop.State.LEFT){walk++;if (a.exit>=240&&a.exit<260)pause++;}
    if(a.desk-a.spec.arrival()>.00001)admin++;
   }
   var w=new Workshop(c,Workshop.days(c,s,5),false,5,true);
   var b=new Workshop(c,Workshop.days(c,s,5),false,5,false);w.advance(3000);b.advance(3000);
   if (w.cars.size()!=b.cars.size()) throw new AssertionError("different arrivals");
   boolean different=false;
   for (int i=0;i<w.cars.size();i++){
    var a=w.cars.get(i);var r=b.cars.get(i);
    if(a.start<0||r.start<0)continue;
    if((int)(a.spec.arrival()/600)<(int)(a.start/600)){
     old++;
     if(r.start-a.start>0.0001){early++;saved+=r.start-a.start;}
     if(a.start-r.start>0.0001)late++;
    }
    if(Math.abs(r.start-a.start)>0.0001){order++;different=true;}
   }
   if(different)shift++;
  }
  if(walk!=41 || pause!=walk || early!=4 || old!=209 || late!=0 || shift!=4 || Math.abs(saved-31.49117)>0.0001)throw new AssertionError("audit results");
  System.out.println("walkaways="+walk+", during break="+pause+", admin positive wait="+admin+", served next day="+old+", earlier="+early+", later="+late+", minutes saved="+saved+", shifted cars="+order+", weeks with different starts="+shift);
 }
}
