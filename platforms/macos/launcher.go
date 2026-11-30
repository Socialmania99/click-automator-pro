// Launch the bundled JavaScript for Automation with macOS's own interpreter.
package main
import ("os";"os/exec";"path/filepath")
func main(){
 exe,err:=os.Executable();if err!=nil{os.Exit(1)}
 script:=filepath.Join(filepath.Dir(exe),"..","Resources","studio.js")
 cmd:=exec.Command("/usr/bin/osascript","-l","JavaScript",script)
 cmd.Stderr=os.Stderr
 if err:=cmd.Run();err!=nil{os.Exit(1)}
}
