// Linux-only simulated Win32 boundary for our own generated patch.
#include <stdlib.h>
#include <stdio.h>
#include <sys/stat.h>
#include <sys/mman.h>
#include <string.h>
#include <unistd.h>
#include <assert.h>
#include <stdint.h>
typedef uint32_t U;
typedef uint16_t W;
typedef void *H;
#define F(x) __attribute__((ms_abi)) x
static int error,calls;
static char *path(W *s){
 static char paths[8][600];static int idx;
 char *o=paths[(++idx)%8];int i=0;
 for(;s[i];i++){assert(i<590);o[i]=s[i]==92?47:s[i];}
 o[i]=0;assert(strstr(o,"..")==NULL);return o;
}
static void ws(W *to,char *s){while(*s)*to++=*s++;*to=0;}
static F(U) GetEnvironmentVariableW(W*a,W*b,U n){ws(b,".");return 1;}
static F(H) CreateFileW(W*p,U access,U sh,H h,U mode,U a,H t){H f=fopen(path(p),mode==1?"wbx":"rb");return f?f:(H)-1;}
static F(int) ReadFile(H f,void*b,U n,U*r,H x){*r=fread(b,1,n,f);return 1;}
static F(int) WriteFile(H f,void*b,U n,U*r,H x){*r=fwrite(b,1,n,f);return 1;}
static F(int) CloseHandle(H h){if(h!=(H)1)fclose(h);return 1;}
static F(int) CopyFileW(W*a,W*b,int e){
 FILE *f=fopen(path(a),"rb"),*g=fopen(path(b),e?"wbx":"wb");if(!f||!g)return 0;
 int c;while((c=fgetc(f))!=EOF)fputc(c,g);fclose(f);fclose(g);return 1;
}
static F(int) MoveFileExW(W*a,W*b,U fl){if(++calls==6&&getenv("FAIL"))return 0;return !rename(path(a),path(b));}
static F(int) DeleteFileW(W*a){return !unlink(path(a));}
static F(int) CreateDirectoryW(W*a,H b){return !mkdir(path(a),0700);}
static F(U) GetFileAttributesW(W*a){error=2;return access(path(a),F_OK)?~0u:32;}
static F(U) GetLastError(void){return error;}
static F(uint64_t) GetTickCount64(void){return 42;}
static F(H) CreateMutexW(H a,int b,W*c){return (H)1;}
static F(int) MessageBoxW(H h,W*m,W*t,U n){return getenv("CANCEL")?2:1;}
static F(void) ExitProcess(U n){exit(n);}
static F(int) RegOpenKeyExW(H a,W*b,U c,U d,H*e){*e=(H)1;return 0;}
static F(int) RegQueryValueExW(H h,W*a,H b,U*t,W*v,U*sz){
 char value[24]={0};FILE*f=fopen("version","r");assert(fread(value,1,5,f)==5);fclose(f);ws(v,value);*sz=12;*t=1;return 0;
}
static F(int) RegSetValueExW(H a,W*b,U c,U d,W*v,U n){if(getenv("REG"))return 1;FILE*f=fopen("version","w");fputs(path(v),f);fclose(f);return 0;}
static F(int) RegCloseKey(H x){return 0;}
static F(H) CreateToolhelp32Snapshot(U a,U b){return (H)1;}
static F(int) Process32FirstW(H h,void*p){ws((W*)((char*)p+44),getenv("BUSY")?"VietnameseSubtitleAIDubberPro.exe":"other.exe");return 1;}
static F(int) Process32NextW(H h,void*p){error=18;return 0;}
static F(int) lstrcmpiW(W*a,W*b){return strcasecmp(path(a),path(b));}
#define X(n) if(!strcmp(s,#n))return n;
static void *lookup(char*s){
 X(GetEnvironmentVariableW) X(CreateFileW) X(ReadFile) X(WriteFile) X(CloseHandle) X(CopyFileW) X(MoveFileExW) X(DeleteFileW) X(CreateDirectoryW) X(GetFileAttributesW) X(GetLastError) X(GetTickCount64) X(CreateMutexW) X(MessageBoxW) X(ExitProcess) X(RegOpenKeyExW) X(RegQueryValueExW) X(RegSetValueExW) X(RegCloseKey) X(CreateToolhelp32Snapshot) X(Process32FirstW) X(Process32NextW) X(lstrcmpiW)
 abort();
}
#define D(x) (*(U*)(x))
int main(int argc,char**argv){
 FILE*f=fopen(argv[1],"rb");char b[1024];assert(fread(b,1,1024,f)==1024);
 char*o=b+152;
 char*mem=mmap(0,D(o+56),7,MAP_ANON|MAP_PRIVATE,-1,0);assert(mem!=MAP_FAILED);
 for(int i=0;i<7;i++){char*s=o+240+40*i;fseek(f,D(s+20),0);assert(fread(mem+D(s+12),1,D(s+16),f)==D(s+16));}
 fclose(f);
 for(char*d=mem+D(o+120);D(d);d+=20){
  uint64_t *a=(void*)(mem+D(d+16));for(;*a;a++)*a=(uint64_t)lookup(mem+*a+2);
 }
 ((void(__attribute__((ms_abi)) *)(void))(mem+D(o+16)))();
 return 2;
}
