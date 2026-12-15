// Run only in a disposable Editor test project with -executeMethod LakonCheck.Run.
using System;
using System.IO;
using System.Reflection;
using UnityEngine;

public static class LakonCheck
{
    [Serializable] sealed class Tag { public string name = ""; public int from = 0, to = 0; }
    [Serializable] sealed class Point { public int x = 0, y = 0; }
    [Serializable] sealed class Meta { public Tag[] frameTags = null; public Point pivot = null; }
    [Serializable] sealed class Data { public Meta meta = null; }

    public static void Run()
    {
        string dir = Directory.GetParent(Application.dataPath).FullName;
        var raw = File.ReadAllText(Path.Combine(dir, "probe.json"));
        var map = JsonUtility.FromJson<Data>(raw);
        var sheet = new Texture2D(2, 2);
        if (!ImageConversion.LoadImage(sheet, File.ReadAllBytes(Path.Combine(dir, "probe.png"))))
            throw new Exception("PNG failed to load");
        sheet.filterMode = FilterMode.Point;
        var actor = new GameObject("Atlas probe");
        actor.SetActive(false);
        var target = actor.AddComponent<SpriteRenderer>();
        var player = actor.AddComponent<PixelLakonPlayer>();
        player.sheet = sheet; player.atlas = new TextAsset(raw);
        const BindingFlags flags = BindingFlags.Instance | BindingFlags.NonPublic;
        // Exercise the same initialization as the runtime in a headless edit-mode test.
        typeof(PixelLakonPlayer).GetMethod("Awake", flags).Invoke(player, null);
        var sprites = (Sprite[])typeof(PixelLakonPlayer).GetField("sprites", flags).GetValue(player);
        if (sprites == null || sprites.Length == 0) throw new Exception("Atlas failed to initialize");
        foreach (var tag in map.meta.frameTags)
        {
            if (!player.Play(tag.name, true) || target.sprite != sprites[tag.from])
                throw new Exception("Cannot start " + tag.name);
            for (int i = tag.from; i <= tag.to; i++)
            {
                Sprite s = sprites[i];
                if (!s || Mathf.Abs(s.pivot.x - map.meta.pivot.x) > 0.01f ||
                    Mathf.Abs(s.rect.height - s.pivot.y - map.meta.pivot.y) > 0.01f)
                    throw new Exception("Bad sprite pivot at index " + i);
            }
        }
        File.WriteAllText(Path.Combine(dir, "passed.txt"),
            Application.unityVersion + " | " + sprites.Length + " sprites, " + map.meta.frameTags.Length + " clips");
    }
}
