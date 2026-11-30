import subprocess, os
OUT='/home/claude/pitchcraftlabs/pitchcraftlabs.github.io/assets/img'
def tile(g1,g2,inner,uid):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><defs>'
            f'<linearGradient id="{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{g1}"/><stop offset="1" stop-color="{g2}"/></linearGradient></defs>'
            f'<rect width="512" height="512" fill="url(#{uid})"/>'
            f'<path d="M0,0 H512 V190 Q256,290 0,150 Z" fill="#fff" opacity=".07"/>{inner}</svg>')
icons={
 # Our Tankaria: village rooftops + community dots
 'our-tankaria': tile('#19C3A6','#0B5E73',
   '<path d="M86,330 L176,240 L266,330 V420 H86 Z" fill="#fff"/>'
   '<path d="M226,300 L336,190 L446,300 V420 H226 Z" fill="#fff" opacity=".92"/>'
   '<rect x="150" y="350" width="52" height="70" rx="10" fill="#0B5E73"/>'
   '<rect x="306" y="320" width="60" height="100" rx="12" fill="#0B5E73"/>'
   '<path d="M336,96 a46,46 0 1,0 40,70 a36,36 0 1,1 -40,-70 Z" fill="#FFD36B"/>','t'),
 # KRIYA: voice waveform + check
 'kriya': tile('#4F8BFF','#3A1FB8',
   ''.join(f'<rect x="{96+i*56}" y="{256-h/2}" width="34" height="{h}" rx="17" fill="#fff"/>' for i,h in enumerate([90,190,280,190,120]))
   +'<circle cx="410" cy="392" r="62" fill="#FF5C7A"/><path d="M380,392 l22,22 l40,-44" stroke="#fff" stroke-width="18" fill="none" stroke-linecap="round" stroke-linejoin="round"/>','k'),
 # Hill Rush: hills + wheel
 'hill-rush': tile('#FFB627','#E5484D',
   '<path d="M0,380 Q120,250 230,330 T512,250 V512 H0 Z" fill="#7A1F2B" opacity=".55"/>'
   '<path d="M0,430 Q150,330 290,400 T512,360 V512 H0 Z" fill="#3B0F1A"/>'
   '<g transform="rotate(-14 256 250)"><rect x="150" y="196" width="210" height="70" rx="26" fill="#fff"/>'
   '<rect x="200" y="156" width="110" height="60" rx="20" fill="#fff"/>'
   '<circle cx="196" cy="276" r="40" fill="#140F2E"/><circle cx="196" cy="276" r="16" fill="#FFB627"/>'
   '<circle cx="320" cy="276" r="40" fill="#140F2E"/><circle cx="320" cy="276" r="16" fill="#FFB627"/></g>','h'),
}
for k,v in icons.items():
    p=f'/tmp/{k}.svg'; open(p,'w').write(v)
    subprocess.run(['rsvg-convert','-w','512','-h','512',p,'-o',f'{OUT}/apps/{k}.png'],check=True)
    subprocess.run(['convert',f'{OUT}/apps/{k}.png','-resize','256x256','-strip','-define','png:compression-level=9',f'{OUT}/apps/{k}.png'],check=True)
