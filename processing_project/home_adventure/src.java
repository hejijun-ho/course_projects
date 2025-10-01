int sizex=1100, sizey=800; //800,600
float ratio=((float)800)/(float)600;//800/600
int live=10;
float yh=500*ratio,xh=-50*ratio,dyh=1*ratio,xwea=-800*ratio,ywea=-800*ratio,dxwea=50*ratio,score=0,step=0,num=1,xin=400*ratio,yin=300*ratio,scorekill=200,scorekill0=200,signal1=700,signal2=700,signal3=700,signal4=700,
standard_speed=30,xtar=-800*ratio,ytar=-800*ratio,xtar1=-800*ratio,ytar1=-800*ratio,xgar=-800*ratio,ygar=-800*ratio,xmys=-800*ratio,ymys=-800*ratio,xfire=-800*ratio,yfire=-800*ratio,xmiror=-800*ratio,ymiror=-800*ratio,xcornu=-800*ratio,ycornu=-800*ratio,timer=0;
boolean launch=false,expla=true,story=true,first_click=true;;      //mouse control
PImage pher,pwea,ptar,ptar1,pgar,pmys,pfire,pmiror,pcornu,pbackground,pexpla,pweagar,pstory,pmirrorcopy,pgarcopy,pfirecopy,pcornucopy;
//import processing.sound.*;
//SoundFile file;

void setup()
{
  frameRate(180);//60
  size(1100,800);
  background(200);
  pwea=loadImage("BackgroundEraser_20220419_174300673 (2).png");
  pher=loadImage("BackgroundEraser_20220419_210840682 (1).png"); // hermit
  ptar1=loadImage("BackgroundEraser_20220420_004919839.png"); //fish king
  ptar=loadImage("BackgroundEraser_20220420_003257481.png"); //witch
  pgar=loadImage("BackgroundEraser_20220420_0055131912.png");
  pmys=loadImage("BackgroundEraser_20220420_002813140.png"); //mystery
  pfire=loadImage("BackgroundEraser_20220420_004038301.png"); //fire
  pmiror=loadImage("BackgroundEraser_20220420_0035112582.png"); //mirror
  pcornu=loadImage("BackgroundEraser_20220420_005740985.png");
  pbackground=loadImage("9a8ba54f6ecd041ed731.jpg"); //background
  pexpla=loadImage("3D47A190-6437-42D4-947F-EE1085471299.jpeg");
  pweagar=loadImage("BackgroundEraser_20220421_015320543.png");
  pstory=loadImage("E9C459FF-AE3E-4AF5-B25A-99F3001DBCEB.jpeg");
  pmirrorcopy=loadImage("BackgroundEraser_20220420_003511258.png");
  pgarcopy=loadImage("BackgroundEraser_20220420_00551319122.png");
  pfirecopy=loadImage("IMG_20220718_142335.png");
  pcornucopy=loadImage("BackgroundEraser_20220420_0057409852.png");
 // file=new SoundFile(this,"music.m4a");
 // file.play();
}
void draw()
{
 if(story==false){
  background(200);
  image(pbackground,0,0,1100,800);
  yh=mouseY;
  image(pher,xh*ratio,yh-80,300*ratio,150*ratio); //hermit appears
  timer=timer+1;

  if (timer%standard_speed==0) //determine where tar and tar1 appear
  {
    ytar=floor(random(0*ratio,600*ratio));
    xtar=floor(random(500*ratio,600*ratio));
    
    ytar1=floor(random(0*ratio,600*ratio));
    xtar1=floor(random(500*ratio,600*ratio));
      
  } 
  image(pgarcopy,50*ratio,550,200*ratio,200*ratio);
  image(pfirecopy,200*ratio,600,150*ratio,150*ratio);
  image(pmiror,300*ratio,600,150*ratio,150*ratio);
  image(pcornucopy,400*ratio,600,150*ratio,150*ratio);
  
  image(ptar,xtar,ytar,300*ratio,200*ratio);
  image(ptar1,xtar1,ytar1,200*ratio,200*ratio);
  
  if(timer%100==0)
  {
    ymys=floor(random(0*ratio,600*ratio));  
    xmys=floor(random(500*ratio,600*ratio));
    standard_speed=30;
    signal1=700;
    signal2=700;
    signal3=700;
    signal4=700;
  }
  image(pmys,xmys,ymys,200*ratio,200*ratio);
  
  if (launch==true)   //move continuously
  {
  
    if(-100*ratio<xwea && xwea<800*ratio)
    {
      xwea=xwea+dxwea;
    }
    else
    {
      xwea=xh;
      ywea=yh;
    }
    
    if (ytar<mouseY&&mouseY<ytar+100*ratio) //aim at witch
    {
      score=score+5;
    }
    if(ytar1<mouseY&&mouseY<ytar1+150*ratio) //aim at fish king,
    {
      score=score-2;
      scorekill=scorekill-2;
      image(pweagar,xh-50*ratio,mouseY-50,300*ratio,150*ratio);
    }
    if (step%50==0&&step!=0)
    {
      step=step+10;
      textAlign(LEFT);     
      text("bonus:+10",630*ratio,30*ratio);
    }
    
    if(ymys<mouseY&&mouseY<ymys+200*ratio)
    {
      num=floor(random(0,5));
      standard_speed=30;
      if(num==1)
      {
        image(pcornucopy,400*ratio,600,150*ratio,150*ratio);
        
        step=step+10;
        live=live+3;
        signal1=0;
      }
      if(num==2)
      {
        image(pmirrorcopy,300*ratio,600,150*ratio,150*ratio);

        standard_speed=70;
        score=0;
        step=step+4;
        signal2=0;
      }
       if(num==3)
      {
        image(pfire,200*ratio,600,150*ratio,150*ratio);

        standard_speed=20;
        step=step-1;
        live=live-1;
        signal3=0;
      }
       if(num==4)
      {
        image(pgar,50*ratio,550,200*ratio,200*ratio);

        step=step-3;
        live=live-3;
        signal4=0;
      }
      ymys=-800*ratio;  
      xmys=-800*ratio;
  }
  if(num==1){image(pcornucopy,400*ratio,600,150*ratio,150*ratio);}
  if(num==2){image(pmirrorcopy,300*ratio,600,150*ratio,150*ratio);}
  if(num==3){image(pfire,200*ratio,600,150*ratio,150*ratio);}
  if(num==4){image(pgar,50*ratio,550,200*ratio,200*ratio);}
  if(score>=600)
  {
    step=step+floor(random(2,12));
    score=0;
  }
  if(step>=150)
  {
    textAlign(LEFT);     
    text("finish",600*ratio,30*ratio);
  }
  image(pwea,xwea,ywea-100,100*ratio,100*ratio);
  
  
  textAlign(LEFT);     
  fill(0);
  text("score:",600*ratio,50*ratio);
  text(floor(score),650*ratio,50*ratio);
  textAlign(LEFT);     
  text("step:",600*ratio,100*ratio);
  text(floor(step),650*ratio,100*ratio);
  line(10*ratio,25*ratio,600*ratio,25*ratio);
  noFill();
  
    
  circle(10*ratio,25*ratio,5*ratio);
  fill(0);
  text(0,(25-15)*ratio,15*ratio);
  noFill();
  circle(600*ratio,25*ratio,5*ratio);
  fill(0);
  text(150,(600-15)*ratio,15*ratio);
  noFill();
  circle(map(50,0,150,10*ratio,600*ratio),25*ratio,5*ratio);
  fill(0);
  text(50,map(50,0,150,10*ratio,600*ratio)-15*ratio,15*ratio);
  text(" (step:+10)",map(50,0,150,10,600)*ratio,15*ratio);
  noFill();
  circle(map(100,0,150,10,600)*ratio,25*ratio,5*ratio);
  fill(0);
  text(100,(map(100,0,150,10,600)-15)*ratio,15*ratio);
  text("  (step:+10)",(map(100,0,150,10,600)+5)*ratio,15*ratio);
  noFill();
  
  if(step<=0||step>=150)
    step=0;
  if(0<=step&&step<=150)
  {
    fill(0);
    circle(map(step,0,150,10*ratio,600*ratio),25*ratio,5*ratio);
    noFill();
    text(floor(step),map(step,0,150,10*ratio,600*ratio),40*ratio);
    text("life:",700*ratio,100*ratio);
    text(live,730*ratio,100*ratio);
  }
  
 }
 
  if(expla==true)
  {image(pexpla,0,0,1100,800);}//image(pexpla,0,0,800*ratio,600*ratio);}
  if(scorekill<0)
  {
    live=live-1;
    scorekill=scorekill0;
  }
  if(live<1)
  {
   expla=true;
   text("game over!!!",100*ratio,300*ratio);
   launch=false;
   expla=true;
   rect(95*ratio,330*ratio,48*ratio,20*ratio);
   text("Restart",100*ratio,345*ratio);
  }

}

  if(story==true){
    image(pstory,0,0,sizex,sizey);
    if(450<mouseX&&mouseX<650 && 700<mouseY&&mouseY<750){
    fill(200);
    rect(450,700,200,50,28);
    noFill();
    
    textSize(40);
    fill(0);
    text("next page",470,735);
    noFill();
    textSize(20);
    }
    else{
    rect(450,700,200,50,28);
    fill(0);
    textSize(40);
    text("next page",470,735);
    noFill();
    textSize(20);
    }
  }
}



void mousePressed()//not move continuously
{
     
    if(mousePressed==true){
      if(450<mouseX&&mouseX<650 && 700<mouseY&&mouseY<750){
        story=false;
      }
      else{
        launch=true;
        expla=false;
        if(95*ratio<mouseX&&mouseX<143*ratio && 330*ratio<mouseY&&mouseY<350*ratio && live<1)
        {
          sizex=1100; sizey=800; //800,600
          live=10;
          yh=500*ratio;xh=-50*ratio;dyh=1*ratio;xwea=-800*ratio;ywea=-800*ratio;dxwea=50*ratio;score=0;step=0;num=1;xin=400*ratio;yin=300*ratio;scorekill=200;scorekill0=200;signal1=700;signal2=700;signal3=700;signal4=700;
          standard_speed=30*ratio;xtar=-800*ratio;ytar=-800*ratio;xtar1=-800*ratio;ytar1=-800*ratio;xgar=-800*ratio;ygar=-800*ratio;xmys=-800*ratio;ymys=-800*ratio;xfire=-800*ratio;yfire=-800*ratio;xmiror=-800*ratio;ymiror=-800*ratio;xcornu=-800*ratio;ycornu=-800*ratio;timer=0;
          launch=false;expla=true;
        }
      }
    
    }
  
}