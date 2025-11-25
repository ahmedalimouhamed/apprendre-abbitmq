const amqp = require('amqplib');
async function sendTask(task){
    try{
        const connection = await amqp.connect("amqp://admin:admin@localhost");
        const channel = await connection.createChannel();

        const queue = 'task_queue';

        await channel.assertQueue(queue, {
            durable: true
        });

        const sent = channel.sendToQueue(
            queue,
            Buffer.from(JSON.stringify(task)),
            {
                persistent: true
            }
        );

        if(sent){
            console.log(`Sent task : ${task.id}`);
        }else{
            console.log(`Failed to send task : ${task.id}`);
        }

        await channel.close();
        await connection.close();

    }catch(error){
        console.error("Error sending task:", error);
    }
}

async function main(){
    console.log("Producer starting...");

    const tasks = [
        {id: 'task-1', duration: 2, type: 'process_data'},
        {id: 'task-2', duration: 1, type: 'send_data'},
        {id: 'task-3', duration: 3, type: 'generate_report'},
        {id: 'task-4', duration: 2, type: 'backup'},
        {id: 'task-5', duration: 1, type: 'cleanup'},
        {id: 'task-6', duration: 2, type: 'process_data'},
        {id: 'task-7', duration: 1, type: 'send_data'},
        {id: 'task-8', duration: 3, type: 'generate_report'},
        {id: 'task-9', duration: 2, type: 'backup'},
        {id: 'task-10', duration: 1, type: 'cleanup'},
    ]

    for(const task of tasks){
        await sendTask(task);
        await new Promise(resolve => setTimeout(resolve, 500));
    }

    console.log("All tasks sent");
    process.exit(0);
}

main();