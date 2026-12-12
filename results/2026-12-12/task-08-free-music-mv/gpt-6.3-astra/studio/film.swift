import Metal
import AppKit
let device=MTLCreateSystemDefaultDevice()!
let q=device.makeCommandQueue()!
let source=try String(contentsOfFile:"sky.metal",encoding:.utf8)
let lib=try device.makeLibrary(source:source,options:nil)
let pipe=try device.makeComputePipelineState(function:lib.makeFunction(name:"draw")!)
let w=1920,h=1080,n=w*h*4
let label=device.makeBuffer(length:n,options:.storageModeShared)!
let ctx=CGContext(data:label.contents(),width:w,height:h,bitsPerComponent:8,bytesPerRow:w*4,space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
func title(_ s:String,_ font:String,_ size:CGFloat,_ gap:CGFloat,_ y:CGFloat){
 let line=CTLineCreateWithAttributedString(NSAttributedString(string:s,attributes:[.font:NSFont(name:font,size:size)!, .kern:gap,.foregroundColor:NSColor.white]))
 ctx.textPosition=CGPoint(x:960-(CTLineGetTypographicBounds(line,nil,nil,nil)-gap)/2,y:y)
 CTLineDraw(line,ctx)
}
title("逆光","HiraMinProN-W6",106,39,222)
title("U M B R A","AvenirNext-DemiBold",22,9,158)
let out=device.makeBuffer(length:n,options:.storageModeShared)!
let args=CommandLine.arguments.dropFirst().compactMap{Int($0)}
for i in args.isEmpty ? Array(0..<2880) : args {
 autoreleasepool {
 let c=q.makeCommandBuffer()!
 let e=c.makeComputeCommandEncoder()!
 e.setComputePipelineState(pipe)
 e.setBuffer(out,offset:0,index:0)
 var f=Float(i)/30
 e.setBytes(&f,length:4,index:1)
 e.setBuffer(label,offset:0,index:2)
 e.dispatchThreads(MTLSize(width:w,height:h,depth:1),threadsPerThreadgroup:MTLSize(width:16,height:16,depth:1))
 e.endEncoding()
 c.commit()
 c.waitUntilCompleted()
 if let err=c.error {fatalError(err.localizedDescription)}
 fwrite(out.contents(),1,n,stdout)
 }
}
