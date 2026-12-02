using System;
using System.Collections;
using System.IO;
using UnityEngine;

[DefaultExecutionOrder(18000)]
public sealed class AkazureHair : MonoBehaviour {
    public static void Init() {
        var go=new GameObject("Akazure hair loader");
        DontDestroyOnLoad(go);
        go.AddComponent<AkazureHair>();
    }
    sealed class Joint {
        public int family;
        public Vector3 rest,offset,velocity;
        public Transform bone;
    }
    SkinnedMeshRenderer target;
    Transform head,chair;
    Joint[] joints;
    Vector3 lagPosition,lastHead;
    Quaternion lagRotation;

    IEnumerator Start() {
        while(true) {
            if(target==null) foreach(var r in FindObjectsOfType<SkinnedMeshRenderer>())
                if(r.name=="Face" && r.sharedMesh!=null && r.sharedMesh.vertexCount==114410 && r.sharedMesh.bindposes.Length==r.bones.Length+288){Attach(r);break;}
            yield return new WaitForSecondsRealtime(1);
        }
    }
    void Attach(SkinnedMeshRenderer r) {
        var bones=r.bones;
        using(var reader=new BinaryReader(typeof(AkazureHair).Assembly.GetManifestResourceStream("rig.bin"))) {
            int start=reader.ReadInt32();head=bones[reader.ReadInt32()];int n=reader.ReadInt32();
            Array.Resize(ref bones,start+n);joints=new Joint[n];
            for(int i=0;i<n;i++){
                reader.ReadInt32();
                var j=new Joint();j.family=reader.ReadInt32();
                j.rest=new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
                j.bone=new GameObject("AkazureStrand"+i).transform;j.bone.SetParent(head,false);j.bone.localPosition=j.rest;
                joints[i]=j;bones[start+i]=j.bone;
            }
        }
        r.bones=bones;target=r;lastHead=lagPosition=head.position;lagRotation=head.rotation;chair=null;
        Debug.Log("AkazureHair v11 active: "+joints.Length+" joints on "+r.name);
        float nearest=float.PositiveInfinity;
        foreach(var mf in FindObjectsOfType<MeshFilter>()) if(mf.name=="m_Chair"){
            float d=(head.position-mf.transform.position).sqrMagnitude;
            if(d<nearest){nearest=d;chair=mf.transform;}
        }
    }
    static float Ease(float t){t=Mathf.Clamp01(t);return t*t*(3f-2f*t);}
    void LateUpdate() {
        if(target==null || head==null || Time.deltaTime<=0)return;
        float dt=Time.deltaTime;
        bool jump=dt>.25f || head.InverseTransformPoint(lastHead).sqrMagnitude>.12f;
        float follow=jump?1f:1f-Mathf.Exp(-4.1f*dt);
        lagPosition=Vector3.Lerp(lagPosition,head.position,follow);
        lagRotation=Quaternion.Slerp(lagRotation,head.rotation,follow);
        lastHead=head.position;
        Vector3 shift=head.InverseTransformPoint(lagPosition);
        Quaternion turn=Quaternion.Inverse(head.rotation)*lagRotation;
        Vector3 gravity=head.InverseTransformDirection(Vector3.down);
        int steps=Mathf.Max(1,Mathf.CeilToInt(Mathf.Min(.15f,dt)*100f));
        float h=Mathf.Min(.15f,dt)/steps;
        float t=Time.time;
        foreach(var j in joints){
            bool side=j.family==1, back=j.family==2;
            Vector3 sample=side?new Vector3(Mathf.Sign(j.rest.x)*.1f,-.095f,.045f):j.rest;
            float freedom=side?.82f:(back?Ease((.20f-sample.y)/.54f):.20f);
            Vector3 motion=(shift+turn*sample-sample)*(1.75f*freedom);
            // Long locks settle towards gravity as the character leans.
            motion+=new Vector3(gravity.x,0,gravity.z)*((back?.052f:.012f)*freedom);
            // A mild, spatially coherent breeze. Only the loose lengths respond.
            float phase=sample.x*3f+sample.y*1.7f;
            float breeze=Mathf.Sin(t*1.72f+phase)+.35f*Mathf.Sin(t*2.61f-phase);
            float amplitude=(back?.015f:(side?.004f:.001f))*freedom;
            motion+=new Vector3(breeze,.15f*breeze,.45f*Mathf.Sin(t*1.49f+phase))*amplitude;
            float limit=side?.036f:(back?.135f:.009f);
            // Smooth saturation keeps the displacement field continuous across strands.
            motion/=Mathf.Sqrt(1f+motion.sqrMagnitude/(limit*limit));
            if(back && chair!=null && freedom>.001f){
                Vector3 world=head.TransformPoint(j.rest+motion);
                Vector3 q=chair.InverseTransformPoint(world);
                float surface=-.188f-.26f*(q.y-.62f);
                float margin=surface-q.z;
                float contact=Ease((q.y-.55f)/.17f)*Ease((1.28f-q.y)/.16f)
                    *Ease((.27f-Mathf.Abs(q.x))/.12f)*Ease((.24f-margin)/.16f);
                float push=.016f*Ease(margin/.08f)*contact*freedom;
                motion+=head.InverseTransformVector(chair.TransformVector(Vector3.forward*push));
            }
            float omega=back?8.8f:(side?12f:16f);
            if(jump){j.offset=motion;j.velocity=Vector3.zero;}
            else for(int step=0;step<steps;step++){
                j.velocity+=((motion-j.offset)*(omega*omega)-j.velocity*(1.4f*omega))*h;
                j.offset+=j.velocity*h;
            }
            j.bone.localPosition=j.rest+j.offset;
        }
    }
}

