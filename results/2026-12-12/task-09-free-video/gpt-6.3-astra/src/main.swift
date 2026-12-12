import Metal
import Foundation
let d=MTLCreateSystemDefaultDevice()!,q=d.makeCommandQueue()!
let args=CommandLine.arguments
let w=Int(args[1])!,h=Int(args[2])!,start=Int(args[3])!,end=Int(args[4])!,step=Int(args[5])!
let lib=try d.makeLibrary(source:String(contentsOfFile:"src/film.metal",encoding:.utf8),options:nil)
let pipes=try ["scene","finish"].map{try d.makeComputePipelineState(function:lib.makeFunction(name:$0)!)}
let buf=d.makeBuffer(length:w*h*8,options:.storageModePrivate)!, out=d.makeBuffer(length:w*h*4,options:.storageModeShared)!
let mask=try Data(contentsOf:URL(fileURLWithPath:"src/title.raw")).withUnsafeBytes{d.makeBuffer(bytes:$0.baseAddress!,length:$0.count,options:.storageModeShared)!}
for f in stride(from:start,to:end,by:step){
autoreleasepool{
let cmd=q.makeCommandBuffer()!
var v=SIMD4<Float>(Float(w),Float(h),Float(f)/30,Float(f))
for p in pipes {
let e=cmd.makeComputeCommandEncoder()!
e.setComputePipelineState(p);e.setBuffer(mask,offset:0,index:3); e.setBuffer(buf,offset:0,index:0);e.setBuffer(out,offset:0,index:1);e.setBytes(&v,length:16,index:2)
e.dispatchThreads(MTLSize(width:w,height:h,depth:1),threadsPerThreadgroup:MTLSize(width:16,height:8,depth:1));e.endEncoding()
}
cmd.commit();cmd.waitUntilCompleted()
if let err=cmd.error{fatalError(err.localizedDescription)}
FileHandle.standardOutput.write(Data(bytesNoCopy:out.contents(),count:w*h*4,deallocator:.none))
if f%30==0 {fputs("\(f) \(cmd.gpuEndTime-cmd.gpuStartTime)\n",stderr)}
}
}
