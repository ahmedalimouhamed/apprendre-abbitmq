const amqp = require('amqplib');

async function main(){
    try{
        console.log("Worker starting...");

        const connection = await amqp.connect("amqp://admin:admin@localhost");
        const channel = await connection.createChannel();

        const queue = 'task_queue';
        
        await channel.assertQueue(queue, {
            durable: true
        });

        channel.prefetch(1);

        console.log(`worker connected. waiting for tasks in queue: ${queue}`);

        channel.consume(queue, async(msg) => {
            if(msg !== null){
                try{
                    const task = JSON.parse(msg.content.toString());
                    console.log(`Processing task: ${task.id} (duration ${task.duration} seconds)`);
                    await new Promise(resolve => setTimeout(resolve, task.duration * 1000));
                    console.log(`Task ${task.id} completed`);
                    channel.ack(msg);
                }catch(error){
                    console.error("Error processing task:", error);
                    channel.nack(msg, false, false);
                }
            }
        }, {
            noAck: false
        })
    }catch(error){
        console.error("Error in main:", error);
    }
}

process.on('SIGINT', () => {
    console.log("Worker stopping...");
    process.exit(0);
});

main();