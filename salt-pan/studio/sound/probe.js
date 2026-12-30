/* for checking the ear itself: a steady 1000 Hz at the exhaust tip, 94 dB at one metre. What comes out is known beforehand (checks in check.py: --ear) */
module.exports=(K,N)=>{const b=N.buf();for(let i=0;i<b.length;i++)b[i]=Math.SQRT2*Math.sin(K.TAU*1000*i/K.SR);return {sources:[{name:'probe',stem:'details',buf:b,path:N.spot([-2.3,.66,.55]),ground:0}]};};
