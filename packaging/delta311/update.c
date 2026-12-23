// Windows x64, per-user patch. Exact base comparison before writing any files.
typedef unsigned int U;
typedef unsigned long long Q;
typedef __WCHAR_TYPE__ W;
typedef const W *S;
typedef void *H;
#define API(name,ret,...) extern ret (*name)(__VA_ARGS__)
API(GetEnvironmentVariableW,U,S,W*,U);
API(CreateFileW,H,S,U,U,H,U,U,H);
API(ReadFile,int,H,void*,U,U*,H);
API(WriteFile,int,H,const void*,U,U*,H);
API(CloseHandle,int,H);
API(CopyFileW,int,S,S,int);
API(MoveFileExW,int,S,S,U);
API(DeleteFileW,int,S);
API(CreateDirectoryW,int,S,H);
API(GetFileAttributesW,U,S);
API(GetLastError,U,void);
API(GetTickCount64,Q,void);
API(CreateMutexW,H,H,int,S);
API(MessageBoxW,int,H,S,S,U);
API(ExitProcess,void,U);
API(RegOpenKeyExW,int,H,S,U,U,H*);
API(RegQueryValueExW,int,H,S,H,U*,W*,U*);
API(RegSetValueExW,int,H,S,U,U,S,U);
API(RegCloseKey,int,H);
typedef struct {U size,usage,pid; Q heap; U module,threads,parent,priority,flags; W name[260];} Entry;
API(CreateToolhelp32Snapshot,H,U,U);
API(Process32FirstW,int,H,Entry*);
API(Process32NextW,int,H,Entry*);
API(lstrcmpiW,int,S,S);
#define INVALID ((H)-1)
#define TITLE L"Video Dubber Pro • 3.1.1"
#define APP L"VietnameseSubtitleAIDubberPro.exe"
#define KEY L"Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\VietnameseSubtitleAIDubberPro"
typedef struct {S path; const char *old,*fresh; U n,m;} File;
#include "files.h"
static W dir[300],backup[360],dest[500],bak[500],temp[520],version[40];
static int written[COUNT],staged[COUNT];
static char buf[8192];
static H key;
static void join(W *d,S a,S b){
 while(*a)*d++=*a++;
 while(*b)*d++=*b++;
 *d=0;
}
static int msg(S s,U flags){return MessageBoxW(0,s,TITLE,flags);}
static int fail(S s){msg(s,16);return 1;}
static int busy(void){
 H h=CreateToolhelp32Snapshot(2,0); if(h==INVALID)return 1;
 Entry e;e.size=sizeof e;
 if(!Process32FirstW(h,&e)){CloseHandle(h);return 1;}
 do{if(!lstrcmpiW(e.name,APP)){CloseHandle(h);return 1;}}while(Process32NextW(h,&e));
 U code=GetLastError();CloseHandle(h);return code!=18;
}
static void names(File f){
 join(dest,dir,f.path);join(bak,backup,f.path);join(temp,dest,L".311.tmp");
}
static int check(S path,const char *p,U len){
 H h=CreateFileW(path,0x80000000,1,0,3,128,0);
 if(h==INVALID)return 0;
 int ok=0;
 for(;;){
  U n=0;
  if(!ReadFile(h,buf,sizeof buf,&n,0)||n>len)break;
  if(!n){ok=!len;break;}
  for(U j=0;j<n;j++)if(buf[j]!=p[j])goto done;
  len-=n;p+=n;
 }
done:CloseHandle(h);return ok;
}
static int patch(void){
 U n=GetEnvironmentVariableW(L"LOCALAPPDATA",dir,200);
 if(!n||n>=200)return fail(L"LOCALAPPDATA error");
 join(dir+n,L"\\Programs\\VietnameseSubtitleAIDubberPro\\",L"");
 join(dest,dir,APP);
 if(GetFileAttributesW(dest)==~0u)return fail(L"Cần cài bản 3.1.0 ở vị trí mặc định.");
 if(!CreateMutexW(0,0,L"Local\\VietDubPro311")||GetLastError()==183||busy())return fail(L"Hãy lưu dự án và đóng Video Dubber Pro.");
 U bytes=sizeof version,type=0;
 if(RegOpenKeyExW((H)(Q)(long long)-2147483647,KEY,0,3,&key)||
 RegQueryValueExW(key,L"DisplayVersion",0,&type,version,&bytes)||type!=1||bytes!=12||version[5])return fail(L"Không xác định được phiên bản.");
 int current=!lstrcmpiW(version,L"3.1.1");
 if(!current&&lstrcmpiW(version,L"3.1.0"))return fail(L"Chỉ nâng cấp 3.1.0 → 3.1.1.");
 W suffix[17]; Q tick=GetTickCount64();
 for(int i=0;i<16;i++){suffix[i]=L"0123456789ABCDEF"[tick&15];tick>>=4;}suffix[16]=0;
 join(backup,dir,L"backup_310_");
 W *end=backup;while(*end)end++;join(end,suffix,L"\\");
 for(int i=0;i<COUNT;i++){
  File f=file_at(i);names(f);
  if(check(dest,f.fresh,f.m))continue;
  if(current||(f.n?!check(dest,f.old,f.n):(GetFileAttributesW(dest)!=~0u||GetLastError()!=2)))return fail(dest);
 }
 if(current){msg(L"Đã có 3.1.1.",64);return 0;}
 if(msg(L"Nâng cấp từ 3.1.0 lên 3.1.1? Đóng app trong khi cập nhật. Giữ dự án và model.",33)!=1)return 0;
 if(busy()||!CreateDirectoryW(backup,0))return fail(L"App đang chạy hoặc không tạo được bản sao lưu.");
 S dirs[]={L"_internal",L"_internal\\app",L"_internal\\core",L"_internal\\tts"};
 for(int i=0;i<4;i++){join(bak,backup,dirs[i]);if(!CreateDirectoryW(bak,0))return fail(bak);}
 for(int i=0;i<COUNT;i++){
  File f=file_at(i);names(f);
  if(check(dest,f.fresh,f.m))continue;
  if(f.n&&(!CopyFileW(dest,bak,1)||!check(bak,f.old,f.n)))goto rollback;
  H h=CreateFileW(temp,0x40000000,0,0,1,128,0);
  if(h==INVALID)goto rollback;
  staged[i]=1;U size=0;
  int ok=WriteFile(h,f.fresh,f.m,&size,0);
  CloseHandle(h);if(!ok||size!=f.m||!check(temp,f.fresh,f.m))goto rollback;
 }
 if(busy())goto rollback;
 for(int i=0;i<COUNT;i++)if(staged[i]){
  File f=file_at(i);names(f);
  if(f.n&&!check(dest,f.old,f.n))goto rollback;
  if(!MoveFileExW(temp,dest,8|(f.n?1:0)))goto rollback;
  written[i]=1;staged[i]=0;
 }
 if(RegSetValueExW(key,L"DisplayVersion",0,1,L"3.1.1",12))goto rollback;
 RegCloseKey(key);msg(L"Đã cập nhật 3.1.1. Mở ứng dụng từ Start Menu.",64);return 0;
rollback:
 for(int i=COUNT-1;i>=0;i--){
  File f=file_at(i);names(f);
  if(staged[i])DeleteFileW(temp);
  if(written[i]){
   if(f.n)CopyFileW(bak,dest,0);else DeleteFileW(dest);
  }
 }
 msg(L"Lỗi cập nhật. Kiểm tra bản sao lưu trước khi chạy lại.",16);return fail(backup);
}
void start(void){ExitProcess(patch());}
