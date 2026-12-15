
using System;
using UnityEngine;

// Assign the whole PNG and matching JSON in the Inspector. Use one instance per actor.
[DisallowMultipleComponent, RequireComponent(typeof(SpriteRenderer))]
public sealed class PixelLakonPlayer : MonoBehaviour
{
    public Texture2D sheet;
    public TextAsset atlas;
    public string startClip = "idle";
    [Min(1f)] public float pixelsPerUnit = 32f;
    [Min(0f)] public float playbackRate = 1f;
    public bool faceLeft;
    public float SpeedPixelsPerSecond => active == null ? 0 : active.speedPxPerSec * playbackRate;

    // Field names match the JSON schema, including lower-case 'from' and 'to'.
#pragma warning disable 0649
    [Serializable] sealed class Box { public int x, y, w, h; }
    [Serializable] sealed class Frame { public Box frame; public int duration; }
    [Serializable] sealed class Tag
    {
        public string name;
        public int from, to;
        public bool loop;
        public float speedPxPerSec;
    }
    [Serializable] sealed class Meta { public Box pivot, size; public Tag[] frameTags; }
    [Serializable] sealed class Data { public Frame[] frames; public Meta meta; }
#pragma warning restore 0649

    Data data;
    Tag active;
    SpriteRenderer target;
    Sprite[] sprites;
    int current;
    float elapsed;
    bool stopped;

    void Awake()
    {
        target = GetComponent<SpriteRenderer>();
        if (!sheet || !atlas || pixelsPerUnit <= 0) { Fail("Assign the PNG, JSON and a positive PPU."); return; }
        data = JsonUtility.FromJson<Data>(atlas.text);
        if (data?.meta?.size == null || data.meta.pivot == null || data.frames == null ||
            data.meta.frameTags == null || data.meta.frameTags.Length == 0 ||
            data.meta.size.w != sheet.width || data.meta.size.h != sheet.height)
        { Fail("Verify atlas and import size."); return; }
        var p = data.meta.pivot;
        sprites = new Sprite[data.frames.Length];
        for (int i = 0; i < data.frames.Length; i++)
        {
            var f = data.frames[i];
            var r = f?.frame;
            if (r == null || f.duration <= 0 || r.x < 0 || r.y < 0 || r.w <= 0 || r.h <= 0 ||
                r.x + r.w > sheet.width || r.y + r.h > sheet.height)
            { Fail("Invalid frame " + i); return; }
            var rect = new Rect(r.x, sheet.height - r.y - r.h, r.w, r.h);
            var pivot = new Vector2((float)p.x/r.w, 1f-(float)p.y/r.h);
            sprites[i] = Sprite.Create(sheet, rect, pivot, pixelsPerUnit, 0, SpriteMeshType.FullRect);
        }
        foreach (var t in data.meta.frameTags)
            if (t == null || t.from < 0 || t.to < t.from || t.to >= sprites.Length)
            { Fail("Invalid clip bounds."); return; }
        target.flipX = faceLeft;
        if (!Play(startClip)) Play(data.meta.frameTags[0].name);
    }

    // Calling Play every update is safe. Set restart to explicitly restart the clip.
    public bool Play(string clip, bool restart = false)
    {
        if (data == null || sprites == null || !enabled) return false;
        foreach (var t in data.meta.frameTags)
        {
            if (t.name != clip) continue;
            if (!restart && t == active) return true;
            active = t;
            current = t.from;
            elapsed = 0;
            stopped = false;
            target.sprite = sprites[current];
            return true;
        }
        return false;
    }

    void Update()
    {
        target.flipX = faceLeft;
        if (active == null || stopped) return;
        elapsed += Time.deltaTime * 1000f * Mathf.Max(0f, playbackRate);
        while (elapsed >= data.frames[current].duration)
        {
            elapsed -= data.frames[current].duration;
            if (current < active.to) current++;
            else if (active.loop) current = active.from;
            else { stopped = true; break; }
        }
        target.sprite = sprites[current];
    }

    void Fail(string message) { Debug.LogError("Pixel Lakon: " + message, this); enabled = false; }
    void OnDestroy()
    {
        if (sprites != null) foreach (var s in sprites) if (s) Destroy(s);
    }
}
