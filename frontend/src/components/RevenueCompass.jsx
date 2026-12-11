export default function RevenueCompass() {
  function orient(event) {
    if (event.pointerType==="touch" || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const node=event.currentTarget, rect=node.getBoundingClientRect();
    node.style.setProperty("--yaw", (36*(event.clientX-rect.left)/rect.width-18)+"deg");
    node.style.setProperty("--pitch",(22*(event.clientY-rect.top)/rect.height-11)+"deg");
  }
  return <div className="compass-stage" aria-hidden="true" onPointerMove={orient}
    onPointerLeave={e=>{e.currentTarget.style.removeProperty("--yaw");e.currentTarget.style.removeProperty("--pitch");}}>
    <div className="compass-model"><i/><i/><i/><b/></div>
  </div>;
}
