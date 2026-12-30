#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8;
int main(int c,char**v){ FILE*f=fopen(v[1],"rb");fseek(f,0,2);int n=ftell(f);rewind(f);u8*d=malloc(n+300);fread(d,1,n,f);fclose(f);
 int*head=malloc(4*(1<<16)),*prev=malloc(4*n),*L=calloc(n+1,4),*O=calloc(n+1,4);memset(head,-1,4*(1<<16));
 for(int i=0;i<n;i++){ if(i+3<=n){ int h=((d[i]<<16|d[i+1]<<8|d[i+2])*2654435761u)>>16&0xFFFF; int mx=n-i<273?n-i:273;
  for(int j=head[h];j>=0&&i-j<=4096;j=prev[j]){int l=0;while(l<mx&&d[j+l]==d[i+l])l++; if(l>L[i]){L[i]=l;O[i]=i-j;if(l==mx)break;}}
  prev[i]=head[h];head[h]=i;}}
 int*C=malloc(4*(n+1)),*B=malloc(4*(n+1));C[n]=0;
 for(int i=n-1;i>=0;i--){C[i]=C[i+1]+9;B[i]=1;for(int l=3;l<=L[i];l++){int k=C[i+l]+(l<18?17:25);if(k<C[i]){C[i]=k;B[i]=l;}}}
 u8*o=malloc(n*2+32);memcpy(o,"Yaz0",4);o[4]=n>>24;o[5]=n>>16;o[6]=n>>8;o[7]=n;memset(o+8,0,8);int p=16,i=0;
 while(i<n){int fl=p++;o[fl]=0;for(int b=0;b<8&&i<n;b++){int l=B[i];if(l==1){o[fl]|=0x80>>b;o[p++]=d[i];}else{int r=O[i]-1;if(l<18){o[p++]=(l-2)<<4|r>>8;o[p++]=r;}else{o[p++]=r>>8;o[p++]=r;o[p++]=l-18;}}i+=l;}}
 f=fopen(v[2],"wb");fwrite(o,1,p,f);fclose(f);printf("%d\n",p);}
