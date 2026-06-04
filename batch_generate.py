import time
from loguru import logger

from app.models.schema import VideoParams
from app.services import task as tm
from app.utils import utils
from app.config import config

# ---------------------------------------------------------
# BATCH CONFIGURATION
# ---------------------------------------------------------
# Define your topics and corresponding voice preferences here.
# You can also add other VideoParams parameters if needed.
BATCH_TASKS = [
    {
        "video_subject": "What happens if you stay awake for 11 days?",
        "voice_name": "en-US-AndrewNeural",
        "video_script": "What would happen if you stayed awake for 11 days straight? After just 24 hours, your brain starts performing like you're drunk. By day 2, focusing becomes difficult and your reaction time drops dramatically. But things get much worse. Around day 3, many people begin seeing things that aren't there. Shadows move, voices appear, and reality starts to feel distorted. As the days pass, your memory begins to fail and simple conversations become confusing. In 1964, a teenager named Randy Gardner stayed awake for 11 days during a science experiment. By the end, he suffered severe hallucinations and cognitive problems. The scary part is that sleep isn't just rest. It's maintenance for your brain. Without it, your mind slowly starts falling apart while you're still awake to watch it happen."
    },
    {
        "video_subject": "What happens if Earth stops spinning for one second?",
        "voice_name": "en-US-AndrewNeural",
        "video_script": "What would happen if Earth stopped spinning for just one second? At first, that doesn't sound very dangerous. But the Earth rotates at roughly 1,600 kilometers per hour near the equator. If the planet suddenly stopped, the ground beneath you would stop moving instantly, but you wouldn't. Everything not firmly attached to the planet would continue traveling at incredible speeds. Cars, buildings, trees, and even oceans would be thrown forward. Massive winds would sweep across the planet faster than most hurricanes. Entire cities could be destroyed in seconds. The Earth itself would survive, but for that brief moment, nearly everything on its surface would become a high-speed projectile. One second would be enough to completely change the world."
    },
    {
        "video_subject": "Why can't you tickle yourself?",
        "voice_name": "en-US-AndrewNeural",
        "video_script": "Have you ever wondered why you can't tickle yourself? If someone else touches you unexpectedly, you laugh instantly. But when you try it yourself, nothing happens. The reason is that your brain predicts the movement before it occurs. Every time you move your hand, your brain creates an internal prediction of exactly what you're about to feel. Because the sensation is expected, your brain reduces its response to it. In other words, your brain filters out information it already knows is coming. This ability helps you focus on unexpected events in your environment. So the reason you can't tickle yourself isn't because you're doing it wrong. It's because your brain is already one step ahead of you."
    },
    {
        "video_subject": "What actually happens if you're buried alive?",
        "voice_name": "en-US-AndrewNeural",
        "video_script": "What actually happens if you're buried alive? Most people think a lack of oxygen kills you immediately, but that's not what happens first. In a typical coffin, there may be enough air to survive for several hours. The real danger begins when panic sets in. Your heart rate increases, your breathing becomes faster, and you start using oxygen much more quickly. As carbon dioxide builds up, headaches, confusion, and dizziness begin. Every breath becomes harder than the last. Eventually, the air becomes too toxic to support consciousness. The terrifying part is that staying calm could actually extend survival. But in a situation like this, staying calm might be the hardest thing a human could ever do."
    },
    {
        "video_subject": "What happens if you fell into a black hole?",
        "voice_name": "en-US-AndrewNeural",
        "video_script": "What would happen if you fell into a black hole? Most people think you'd be crushed instantly, but that's not actually the first thing that happens. As you get closer, gravity becomes much stronger on your feet than on your head. This difference starts stretching your body longer and longer in a process scientists call spaghettification. Time also begins acting strangely. To someone watching from far away, you'd appear to move slower and slower until you seem frozen in place. But from your perspective, you'd continue falling. The closer you get, the more extreme the stretching becomes. Eventually, every part of your body would be pulled apart atom by atom. A black hole doesn't just kill you—it completely tears apart the very structure of what makes you, you."
    },
    {
        "video_subject": "What is déjà vu?",
        "voice_name": "en-US-AndrewNeural",
        "video_script": "Have you ever walked into a place and felt like you've already lived that exact moment before? That's called déjà vu, and scientists still don't fully understand it. One leading theory suggests your brain accidentally processes a new experience twice. The first signal arrives slightly before the second, making the second one feel like a memory instead of something happening right now. Another theory suggests two parts of your brain briefly fall out of sync. Whatever the cause, the result is bizarre. You know the moment is new, yet it feels strangely familiar at the same time. For a few seconds, your brain tricks you into feeling like you've already seen the future."
    },
    {
        "video_subject": "The disease that prevents sleep forever",
        "voice_name": "en-US-AndrewNeural",
        "video_script": "Did you know there's a disease that can permanently remove your ability to sleep? It's called Fatal Familial Insomnia, and once symptoms begin, there is no cure. At first, people struggle to get a full night's sleep. Then the problem becomes worse and worse until sleeping becomes nearly impossible. As weeks pass, the brain starts failing. Memory declines, concentration disappears, and hallucinations begin. Doctors can help manage symptoms, but they can't stop the disease. Eventually, the body's systems begin shutting down. It's one of the rarest conditions on Earth, but it reveals something terrifying. Humans can survive without food for weeks, but without sleep, the brain slowly destroys itself."
    },
    {
        "video_subject": "What happens if you touched lava?",
        "voice_name": "en-US-AndrewNeural",
        "video_script": "What would happen if you touched lava? Movies often show people sinking into lava like water, but reality is very different. Lava is rock that's so hot it has melted into a liquid. Its temperature can exceed 1,000 degrees Celsius. If you touched it for even a moment, severe burns would occur instantly. But surprisingly, you wouldn't sink very far. Human bodies are generally less dense than lava, meaning they'd tend to stay near the surface. The real danger isn't drowning. It's the extreme heat. Lava can ignite clothing, damage tissue instantly, and cause fatal injuries within seconds. So if you ever see lava up close, the safest choice is simple: stay very far away."
    },
    {
        "video_subject": "What happens if you never left your room again?",
        "voice_name": "en-US-AndrewNeural",
        "video_script": "What would happen if you never left your room again? At first, it might sound relaxing. No traffic, no stress, no responsibilities. But after a few days, your body starts changing. Less sunlight means lower vitamin D levels, which can affect your mood and energy. As weeks pass, your sleep schedule begins drifting because your brain loses natural light cues. Then the mental effects begin. Humans are wired for social interaction, and prolonged isolation can increase anxiety, depression, and even cause hallucinations in extreme cases. The scary part is that it happens gradually, making it hard to notice. Your room feels safe, but for your brain, complete isolation is anything but normal."
    },
    {
        "video_subject": "Why does time fly as an adult?",
        "voice_name": "en-US-AndrewNeural",
        "video_script": "Have you ever wondered why a year felt endless as a child but disappears in what feels like weeks as an adult? One reason is that your brain pays more attention to new experiences. When you're young, almost everything is new, so your brain records more details. But as you get older, daily life becomes more predictable. Fewer new memories are created, making large periods of time feel compressed when you look back. That's why a summer felt huge when you were ten, but entire years seem to vanish as an adult. The clock hasn't changed. The way your brain measures time has."
    },
    {
        "video_subject": "What is a hypnic jerk?",
        "voice_name": "en-US-AndrewNeural",
        "video_script": "Did you know that feeling of falling right before sleep has a name? It's called a hypnic jerk. Just as your body begins relaxing, your brain sometimes misinterprets the sudden drop in muscle activity as an actual fall. To protect you, it sends a powerful signal that causes your muscles to contract instantly. That's why you suddenly jolt awake. Scientists aren't completely sure why this happens, but one theory suggests it's an ancient survival mechanism from when our ancestors slept in trees. Your brain would rather wake you up for no reason than risk you falling to your death."
    },
    {
        "video_subject": "What happens if you swallow a magnet?",
        "voice_name": "en-US-AndrewNeural",
        "video_script": "What would happen if you accidentally swallowed a magnet? One magnet usually passes through the body without causing major problems. But two magnets are a completely different story. If they end up in different parts of your intestines, they can attract each other through the tissue between them. This pressure can cut off blood supply, create holes in the intestines, and lead to serious internal damage. Doctors treat multiple swallowed magnets as a medical emergency because the danger isn't immediate pain—it's what happens silently inside the body. Something smaller than a coin can become life-threatening surprisingly fast."
    },
    {
        "video_subject": "Why can't humans regrow limbs?",
        "voice_name": "en-US-AndrewNeural",
        "video_script": "Have you ever wondered why a starfish can regrow an arm but humans can't regrow a hand? The answer comes down to how our bodies heal. When humans are injured, the priority is speed. Our bodies quickly create scar tissue to close the wound and prevent infection. Some animals take a different approach. Instead of scarring, they activate special cells that rebuild the missing body part piece by piece. Scientists are studying these animals to understand why humans lost most of this ability during evolution. The strange part is that human babies can sometimes regrow small fingertip injuries, hinting that the ability may not be completely gone."
    },
]

# Default parameters to apply to all tasks if not specified in the dictionary above
DEFAULT_PARAMS = {
    "voice_rate": 1.0,
    "video_count": 1,
    "video_aspect": "9:16",
    "video_source": "pexels", # Default source
    # "bgm_type": "random",
}

def main():
    logger.info("Starting batch video generation process...")
    total_tasks = len(BATCH_TASKS)
    
    for i, task_config in enumerate(BATCH_TASKS):
        logger.info(f"\n==================================================")
        logger.info(f"Processing Task {i+1}/{total_tasks}: {task_config.get('video_subject')}")
        logger.info(f"==================================================")
        
        # Merge task specific config with default config
        merged_config = DEFAULT_PARAMS.copy()
        merged_config.update(task_config)
        
        # Generate a unique task ID
        task_id = utils.get_uuid()
        
        try:
            # Initialize the parameters using Pydantic model
            params = VideoParams(**merged_config)
            
            # Start the task sequentially (synchronous block)
            result = tm.start(task_id, params, stop_at="video")
            
            if result:
                logger.success(f"Task {task_id} completed successfully.")
            else:
                logger.error(f"Task {task_id} failed. Check the logs above for more details.")
                
        except Exception as e:
            logger.exception(f"An unexpected error occurred during task {task_id}: {str(e)}")
            
        logger.info(f"Finished processing task {i+1}/{total_tasks}. Moving to next...\n")
        
    logger.info("Batch video generation process completed.")

if __name__ == "__main__":
    main()
