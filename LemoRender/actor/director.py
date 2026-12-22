"""Machine-readable shot acceptance. Only visible surfaces in the camera count."""
def diagnose(report,width,minima):
 alerts=list(report['alerts'])
 for key,required in minima.items():
  n=report['pixels'].get(key,0)
  if n<required:alerts.append(dict(part=key,seen=n,minimum=required,reason='visibility'))
 return dict(frame=report['frame'],ok=not alerts,alerts=alerts,px=report['pixels'],width=width,
             edge=report.get('edge',[]),max_error_mm=round(report['error_mm'],8))
