
extends AnimatedSprite2D
## Godot 4. Attach to AnimatedSprite2D. Include *.json when exporting the game.
@export_file("*.json") var atlas_file: String
@export var start_clip: StringName = &"idle"
var clip_speeds: Dictionary = {}

func _ready() -> void:
    if atlas_file.is_empty() or not FileAccess.file_exists(atlas_file):
        push_error("Pixel Lakon: select the JSON atlas in the Inspector.")
        return
    var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(atlas_file))
    if not (parsed is Dictionary) or not parsed.has("meta") or not parsed.has("frames"):
        push_error("Pixel Lakon: invalid JSON atlas.")
        return
    var meta: Dictionary = parsed["meta"]
    var records: Array = parsed["frames"]
    var sheet_path: String = atlas_file.get_base_dir().path_join(str(meta["image"]))
    var sheet := load(sheet_path) as Texture2D
    if sheet == null or sheet.get_width() != int(meta["size"]["w"]) or sheet.get_height() != int(meta["size"]["h"]):
        push_error("Pixel Lakon: sheet missing or size changed.")
        return
    var clips := SpriteFrames.new()
    clips.remove_animation(&"default")
    for tag in meta["frameTags"]:
        var key := StringName(str(tag["name"]))
        var first := int(tag["from"])
        var last := int(tag["to"])
        if first < 0 or last < first or last >= records.size():
            push_error("Pixel Lakon: invalid clip bounds.")
            return
        clips.add_animation(key)
        clips.set_animation_speed(key, 100.0)
        clips.set_animation_loop(key, bool(tag["loop"]))
        clip_speeds[key] = float(tag.get("speedPxPerSec", 0))
        for index in range(first, last + 1):
            var row: Dictionary = records[index]
            var r: Dictionary = row["frame"]
            var frame_tex := AtlasTexture.new()
            frame_tex.atlas = sheet
            frame_tex.region = Rect2(float(r["x"]), float(r["y"]), float(r["w"]), float(r["h"]))
            frame_tex.filter_clip = true
            clips.add_frame(key, frame_tex, float(row["duration"]) / 10.0)
    if clips.get_animation_names().is_empty():
        push_error("Pixel Lakon: no clips.")
        return
    sprite_frames = clips
    centered = false
    offset = -Vector2(float(meta["pivot"]["x"]), float(meta["pivot"]["y"]))
    texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
    if not clips.has_animation(start_clip):
        start_clip = StringName(clips.get_animation_names()[0])
    play(start_clip)
