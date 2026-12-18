#include <iostream>
#include <fstream>
#include <string>
#include <unordered_set>
#include <charconv>
#include <cstdint>
#include <stdexcept>
using namespace std;
uint64_t id(string_view s){uint64_t n; auto r=from_chars(s.data(),s.data()+s.size(),n); if(r.ec!=errc()||r.ptr!=s.data()+s.size()) throw runtime_error("ID invalido");return n;}
int main(int argc,char**argv){try{
 if(argc!=3) throw runtime_error("Uso: scan targets|edges|names|ranks archivo_filtro");
 ios::sync_with_stdio(false);cin.tie(nullptr);
 string mode=argv[1],line; ifstream f(argv[2]);if(!f)throw runtime_error("No se pudo abrir filtro");
 unordered_set<string> words;unordered_set<uint64_t> ids;
 while(getline(f,line)){if(line.empty())continue;if(mode=="targets"||mode=="ranks")words.insert(line);else ids.insert(id(line));}
 if(mode!="targets"&&mode!="edges"&&mode!="names"&&mode!="ranks")throw runtime_error("Modo invalido");
 if(words.empty()&&ids.empty())return 0;
 uint64_t total=0,matched=0;while(getline(cin,line)){
  if(!line.empty()&&line.back()=='\r')line.pop_back();if(line.empty())continue; ++total;
  if(mode=="ranks"){
   // rank, harmonic value, PageRank position, PageRank value, reversed domain, optional host count
   size_t p[5],start=0;bool ok=true;for(int i=0;i<4;i++){p[i]=line.find('\t',start);if(p[i]==string::npos){ok=false;break;}start=p[i]+1;}
   if(!ok)throw runtime_error("Formato de ranks inesperado");p[4]=line.find('\t',start);if(words.count(line.substr(start,p[4]-start))){cout<<line<<'\n';++matched;}continue;
  }
  auto a=line.find('\t');if(a==string::npos)throw runtime_error("Formato TSV inesperado");auto b=line.find('\t',a+1);
  if(mode=="edges"){
   uint64_t dst=id(string_view(line).substr(a+1,b==string::npos?string::npos:b-a-1));
   if(ids.count(dst)){id(string_view(line).substr(0,a));cout<<line<<'\n';++matched;}
  }else{
   auto name=line.substr(a+1,b==string::npos?string::npos:b-a-1);
   if((mode=="targets"&&words.count(name))||(mode=="names"&&ids.count(id(string_view(line).substr(0,a))))){cout<<line<<'\n';++matched;}
  }
  if(total%100000000==0)cerr<<mode<<": "<<total<<" filas, "<<matched<<" coincidencias\n";
 }
 if(cin.bad()||!cout)throw runtime_error("Error de lectura/escritura");cerr<<mode<<": "<<total<<" filas; "<<matched<<" coincidencias\n";
 return 0;
 }catch(const exception&e){cerr<<e.what()<<'\n';return 1;}}
